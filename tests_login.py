import urllib.request, urllib.parse, http.cookiejar, sys
base='http://127.0.0.1:5000'
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
# Signup
signup_data={
 'name':'tempuser','email':'tempuser@example.com','password':'testpass','role':'student'
}
req=urllib.request.Request(base+'/signup', data=urllib.parse.urlencode(signup_data).encode(), method='POST')
try:
    resp=op.open(req, timeout=10)
    print('Signup response code:', resp.getcode())
    html=resp.read().decode(errors='ignore')
    print('Signup response len:', len(html))
except Exception as e:
    print('Signup error', e)
# Login
login_data={'email':'tempuser@example.com','password':'testpass'}
req=urllib.request.Request(base+'/login', data=urllib.parse.urlencode(login_data).encode(), method='POST')
try:
    resp=op.open(req, timeout=10)
    print('Login response code:', resp.getcode())
    final_url=resp.geturl()
    print('Login final URL:', final_url)
    html=resp.read().decode(errors='ignore')
    print('Login response len:', len(html))
except Exception as e:
    print('Login error', e)
# Access protected page
try:
    resp=op.open(base+'/student', timeout=10)
    print('/student code', resp.getcode(), 'url', resp.geturl())
    html=resp.read().decode(errors='ignore')
    print('student page len', len(html))
except Exception as e:
    print('/student error', e)
print('Cookies:', [(c.name,c.value) for c in cj])
