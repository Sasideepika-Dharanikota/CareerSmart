text=open('app.py','r',encoding='utf-8').read()
print('count """ ->', text.count('"""'))
print("count ''' ->", text.count("'''"))
for i,ln in enumerate(text.splitlines(),1):
    if '"""' in ln or "'''" in ln:
        print(i, ln)
