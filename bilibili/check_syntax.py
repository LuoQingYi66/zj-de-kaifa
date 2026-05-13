import sys,traceback
path = r'd:\kaifa\Python\python\bilibili\crawl_bv1Fmc4zFEwe.py'
try:
    with open(path, 'rb') as f:
        s = f.read().decode('utf-8')
    compile(s, path, 'exec')
    print('COMPILE_OK')
except Exception as e:
    traceback.print_exc()
    sys.exit(1)
