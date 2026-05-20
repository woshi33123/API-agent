"""Install reportlab for PDF testing."""
import os, re, subprocess, sys, urllib.request, urllib.parse, urllib.error

BASE_URL = 'https://pypi.tuna.tsinghua.edu.cn/simple'
NO_PROXY = urllib.request.ProxyHandler({})
opener = urllib.request.build_opener(NO_PROXY)

def download_wheel(pkg_name):
    resp = opener.open(f'{BASE_URL}/{pkg_name}/', timeout=30)
    html = resp.read().decode()
    candidates = re.findall(r'href="([^"]+)"', html)
    wheels = [c for c in candidates if '.whl' in c]
    if sys.platform == 'win32':
        native = [c for c in wheels if 'win_amd64' in c]
        if native:
            wheels = native
    py_version = f'cp{sys.version_info.major}{sys.version_info.minor}'
    versioned = [c for c in wheels if py_version in c]
    picks = versioned or wheels or [c for c in candidates if '.tar.gz' in c]
    if not picks:
        return None
    url = picks[-1]
    if url.startswith('http'):
        pass
    elif url.startswith('/'):
        base = urllib.parse.urlparse(BASE_URL)
        url = f'{base.scheme}://{base.netloc}{url}'
    else:
        from urllib.parse import urljoin
        url = urljoin(BASE_URL + '/', url)
    url = url.split('#')[0]
    filename = url.rsplit('/')[-1]
    filepath = os.path.join(os.path.dirname(__file__), filename)
    print(f'  Downloading {filename}...', end=' ', flush=True)
    data = opener.open(url, timeout=120).read()
    with open(filepath, 'wb') as f:
        f.write(data)
    print('done')
    return filepath

for pkg in ['reportlab']:
    whl = download_wheel(pkg)
    if not whl:
        continue
    r = subprocess.run([sys.executable, '-m', 'pip', 'install', whl, '--no-deps'],
                      capture_output=True, text=True, timeout=60)
    os.unlink(whl)
    if r.returncode == 0:
        print(f'  {pkg} installed OK')
    else:
        print(f'  FAIL: {(r.stdout + r.stderr)[-200:]}')

print('Done')
