<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] == 'OPTIONS') {
    exit(0);
}

// Enable error logging
error_reporting(E_ALL);
ini_set('display_errors', 0);
ini_set('log_errors', 1);

try {
    error_log("=== EBOOK PAYMENT INITIATION STARTED ===");
    
    // Check if required files exist
    if (!file_exists(__DIR__ . '/config/database.php')) {
        throw new Exception('Database config file not found');
    }
    
    if (!file_exists(__DIR__ . '/paystack_config.php')) {
        throw new Exception('PayStack config file not found');
    }
    
    require_once(__DIR__ . '/config/database.php');
    require_once(__DIR__ . '/paystack_config.php');
    
    // Get input data
    $input = json_decode(file_get_contents("php://input"), true);
    error_log("Ebook payment input received: " . print_r($input, true));
    
    if (!$input) {
        throw new Exception('No input data received');
    }
    
    // Validate input
    $required_fields = ['reference', 'email', 'amount', 'ebook_title'];
    $missing_fields = [];
    
    foreach ($required_fields as $field) {
        if (empty($input[$field])) {
            $missing_fields[] = $field;
        }
    }
    
    if (!empty($missing_fields)) {
        throw new Exception('Missing required fields: ' . implode(', ', $missing_fields));
    }
    
    $reference = $input['reference'];
    $email = $input['email'];
    $amount = $input['amount'] * 100; // Convert to kobo
    $ebook_title = $input['ebook_title'];
    
    error_log("Processing ebook payment: Ref=$reference, Email=$email, Amount=$amount, Ebook=$ebook_title");
    
    // Initialize PayStack transaction
    $url = PayStackConfig::BASE_URL . '/transaction/initialize';
    
    $fields = [
        'email' => $email,
        'amount' => $amount,
        'reference' => $reference,
        'callback_url' => 'http://' . $_SERVER['HTTP_HOST'] . '/Homeland-website/ebook-payment-verification.html',
        'metadata' => [
            'custom_fields' => [
                [
                    'display_name' => "Ebook Purchase",
                    'variable_name' => "ebook_purchase",
                    'value' => $ebook_title
                ],
                [
                    'display_name' => "Product Type",
                    'variable_name' => "product_type", 
                    'value' => "ebook"
                ]
            ]
        ]
    ];
    
    error_log("PayStack ebook request: " . json_encode($fields));
    
    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, $url);
    curl_setopt($ch, CURLOPT_POST, true);
    curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($fields));
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_HTTPHEADER, PayStackConfig::getHeaders());
    curl_setopt($ch, CURLOPT_TIMEOUT, 30);
    
    $response = curl_exec($ch);
    $http_code = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    $curl_error = curl_error($ch);
    curl_close($ch);
    
    error_log("PayStack ebook response - HTTP Code: $http_code");
    error_log("PayStack ebook response: " . $response);
    
    if ($curl_error) {
        throw new Exception('cURL Error: ' . $curl_error);
    }
    
    if (!$response) {
        throw new Exception('Empty response from PayStack');
    }
    
    $result = json_decode($response, true);
    
    if (!$result) {
        throw new Exception('Invalid JSON response from PayStack');
    }
    
    if ($result['status'] === true) {
        // Update database with PayStack reference
        try {
            $database = new Database();
            $db = $database->getConnection();
            
            $query = "UPDATE ebook_purchases 
                     SET paystack_reference = :paystack_ref, 
                         payment_gateway = 'paystack',
                         updated_at = NOW()
                     WHERE reference = :reference";
            
            $stmt = $db->prepare($query);
            $paystack_ref = $result['data']['reference'];
            $stmt->bindParam(':paystack_ref', $paystack_ref);
            $stmt->bindParam(':reference', $reference);
            
            if (!$stmt->execute()) {
                error_log("Ebook database update failed, but PayStack initiation was successful");
            }
            
            error_log("Ebook payment initialized successfully: " . $result['data']['authorization_url']);
            
            echo json_encode([
                "success" => true,
                "message" => "Ebook payment initialized successfully",
                "data" => [
                    "authorization_url" => $result['data']['authorization_url'],
                    "access_code" => $result['data']['access_code'],
                    "reference" => $result['data']['reference']
                ]
            ]);
            
        } catch (Exception $db_error) {
            // Even if database update fails, still return success for PayStack
            error_log("Ebook database error (non-critical): " . $db_error->getMessage());
            
            echo json_encode([
                "success" => true,
                "message" => "Ebook payment initialized (database update failed)",
                "data" => [
                    "authorization_url" => $result['data']['authorization_url'],
                    "access_code" => $result['data']['access_code'],
                    "reference" => $result['data']['reference']
                ]
            ]);
        }
        
    } else {
        $error_msg = $result['message'] ?? 'Failed to initialize ebook payment';
        throw new Exception($error_msg);
    }
    
} catch (Exception $e) {
    error_log("ERROR in initiate_ebook_payment: " . $e->getMessage());
    
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'message' => 'Ebook payment initialization failed',
        'error' => $e->getMessage(),
        'debug' => [
            'file' => $e->getFile(),
            'line' => $e->getLine()
        ]
    ]);
}

error_log("=== EBOOK PAYMENT INITIATION COMPLETED ===");
?>