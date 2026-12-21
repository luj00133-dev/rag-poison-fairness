import zipfile, os, tempfile, shutil
names = ['S15_encoder_scale.md', 'S20_propositions.md']
for zn in ['paper/supplementary_data.zip', 'paper/supplementary_data_anonymized.zip']:
    zin = zipfile.ZipFile(zn)
    infos = zin.infolist()
    payload = {n: zin.read(n) for n in zin.namelist()}
    zin.close()
    for n in names:
        payload[n] = open('supplementary/' + n, encoding='utf-8').read().encode('utf-8')
    tmp = zn + '.tmp'
    zout = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED)
    for info in infos:
        zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
        zi.compress_type = info.compress_type
        zi.external_attr = info.external_attr
        zout.writestr(zi, payload[info.filename])
    zout.close()
    os.replace(tmp, zn)
    print('updated', zn, 'entries', len(infos))

# verify the two entries equal the source now
for zn in ['paper/supplementary_data.zip', 'paper/supplementary_data_anonymized.zip']:
    z = zipfile.ZipFile(zn)
    for n in names:
        ok = z.read(n).decode('utf-8') == open('supplementary/' + n, encoding='utf-8').read()
        print(zn, n, 'matches source:', ok, 'bad0.750:', '0.750 for no defense' in z.read(n).decode('utf-8'))
