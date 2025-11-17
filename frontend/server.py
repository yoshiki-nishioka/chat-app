"""
Lightweight HTTP server for serving React SPA and proxying API requests
"""
from aiohttp import web, ClientSession
import os
import mimetypes

# Backend API URL
BACKEND_URL = "http://backend:5000"

async def proxy_handler(request):
    """Proxy API requests to backend"""
    path = request.match_info.get('path', '')
    # Construct full path including the route prefix
    full_path = request.path
    url = f"{BACKEND_URL}{full_path}"

    async with ClientSession() as session:
        try:
            # Forward the request to backend
            async with session.request(
                method=request.method,
                url=url,
                headers={k: v for k, v in request.headers.items() if k.lower() not in ['host', 'content-length']},
                data=await request.read() if request.method in ['POST', 'PUT', 'PATCH'] else None,
                params=request.rel_url.query
            ) as resp:
                # Return backend response
                body = await resp.read()
                return web.Response(
                    body=body,
                    status=resp.status,
                    content_type=resp.content_type
                )
        except Exception as e:
            print(f"Proxy error: {e}")
            return web.Response(status=502, text=f'Bad Gateway: {str(e)}')

async def serve_static(request):
    """Serve static files from dist directory"""
    # Get requested path
    path = request.match_info.get('path', 'index.html')

    # Remove leading slash
    if path.startswith('/'):
        path = path[1:]

    # Default to index.html for root
    if not path:
        path = 'index.html'

    # Build full file path
    file_path = os.path.join('/app/dist', path)

    # Security: prevent directory traversal
    if not os.path.abspath(file_path).startswith('/app/dist'):
        return web.Response(status=403, text='Forbidden')

    # If file exists, serve it
    if os.path.isfile(file_path):
        # Get MIME type
        content_type, _ = mimetypes.guess_type(file_path)
        if content_type is None:
            content_type = 'application/octet-stream'

        # Read and return file
        with open(file_path, 'rb') as f:
            return web.Response(
                body=f.read(),
                content_type=content_type,
                headers={
                    'Cache-Control': 'public, max-age=31536000' if '/assets/' in path else 'no-cache'
                }
            )

    # SPA fallback: serve index.html for non-existent routes
    index_path = '/app/dist/index.html'
    if os.path.isfile(index_path):
        with open(index_path, 'rb') as f:
            return web.Response(
                body=f.read(),
                content_type='text/html',
                headers={'Cache-Control': 'no-cache'}
            )

    return web.Response(status=404, text='Not Found')

def create_app():
    """Create and configure the application"""
    app = web.Application()

    # API proxy routes
    app.router.add_route('*', '/api/{path:.*}', proxy_handler)
    app.router.add_route('*', '/docs', proxy_handler)
    app.router.add_route('*', '/docs/{path:.*}', proxy_handler)
    app.router.add_route('GET', '/openapi.json', proxy_handler)

    # Static file routes
    app.router.add_get('/', serve_static)
    app.router.add_get('/{path:.*}', serve_static)

    return app

if __name__ == '__main__':
    app = create_app()
    web.run_app(app, host='0.0.0.0', port=80)
