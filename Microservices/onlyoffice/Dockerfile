FROM onlyoffice/documentserver@sha256:3ab6ebc7c605e5a32b7ae3ff19daed4925090245acc8100ce2230bd766c88212

COPY startup.py /usr/local/bin/sighacalco-startup.py

ENTRYPOINT ["/usr/bin/python3", "/usr/local/bin/sighacalco-startup.py"]