const express = require('express');
const { createProxyMiddleware } = require('http-proxy-middleware');
const path = require('path');

const app = express();
const PORT = 3000;

// Proxy /api to FastAPI backend (running on 8001)
app.use('/api', createProxyMiddleware({
  target: 'http://localhost:8001',
  changeOrigin: true,
  logLevel: 'silent'
}));

// Proxy /sockjs-node for React hot reload WebSocket
app.use('/sockjs-node', createProxyMiddleware({
  target: 'http://localhost:3001',
  changeOrigin: true,
  ws: true
}));

// Proxy /admin routes to React app (with path rewrite)
app.use('/admin', createProxyMiddleware({
  target: 'http://localhost:3001',
  changeOrigin: true,
  ws: true,
  pathRewrite: {
    '^/admin': '' // remove /admin prefix when forwarding to React
  },
  onProxyReq: (proxyReq, req) => {
    console.log('Proxying /admin request:', req.url, '-> http://localhost:3001' + req.url.replace('/admin', ''));
  }
}));

// Proxy /static for React static assets (CSS, JS)
app.use('/static', createProxyMiddleware({
  target: 'http://localhost:3001',
  changeOrigin: true,
  logLevel: 'silent'
}));

// Serve static PHP website files from root
app.use(express.static(path.join(__dirname, 'Nigerland-consulate-main')));

// Handle all other routes - serve index.html for PHP site
app.use((req, res) => {
  // Don't serve for API, admin, or static routes
  if (req.path.startsWith('/api') || req.path.startsWith('/admin') || req.path.startsWith('/static')) {
    return res.status(404).send('Not found');
  }
  
  // Check if file exists, otherwise serve PHP index.html
  const filePath = path.join(__dirname, 'Nigerland-consulate-main', req.path);
  res.sendFile(filePath, (err) => {
    if (err) {
      res.sendFile(path.join(__dirname, 'Nigerland-consulate-main', 'index.html'));
    }
  });
});

app.listen(PORT, '0.0.0.0', () => {
  console.log(`Proxy server running on port ${PORT}`);
  console.log(`- PHP Website: http://localhost:${PORT}/`);
  console.log(`- Admin Panel: http://localhost:${PORT}/admin`);
  console.log(`- API: http://localhost:${PORT}/api`);
});
