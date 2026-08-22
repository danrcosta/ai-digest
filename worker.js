export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    
    // Proxy /api/* to local Hermes MCP server via Tailscale
    if (url.pathname.startsWith('/api/')) {
      const apiUrl = `http://100.86.232.77:8443${url.pathname}${url.search}`;
      try {
        const response = await fetch(apiUrl, {
          method: request.method,
          headers: { 'Content-Type': 'application/json' },
          body: request.method === 'POST' ? request.body : undefined
        });
        const data = await response.json();
        return new Response(JSON.stringify(data), {
          status: 200,
          headers: { 
            'Content-Type': 'application/json', 
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Allow-Methods': 'GET, POST, OPTIONS'
          }
        });
      } catch (e) {
        return new Response(JSON.stringify({error: 'MCP server unreachable', detail: e.message}), {
          status: 502,
          headers: { 'Content-Type': 'application/json' }
        });
      }
    }
    
    // Proxy everything else to Cloudflare Pages
    const targetUrl = 'https://ai-digest-7ds.pages.dev' + url.pathname;
    const response = await fetch(targetUrl, {
      headers: { 'User-Agent': request.headers.get('User-Agent') || 'Cloudflare Worker' }
    });
    const html = await response.text();
    
    return new Response(html, {
      status: 200,
      headers: { 
        'Content-Type': 'text/html; charset=utf-8',
        'Access-Control-Allow-Origin': '*'
      }
    });
  }
};
