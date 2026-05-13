import shutil, os
bk='BV19E41197Kc_断点续爬.csv'
csv='BV19E41197Kc评论数据_1000条.csv'
print('backup exists', os.path.exists(bk))
try:
    if os.path.exists(bk):
        if os.path.exists(csv):
            os.remove(csv)
        shutil.move(bk,csv)
        print('moved to', csv)
    else:
        print('no backup')
except Exception as e:
    print('move error', e)
