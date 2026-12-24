sudo sh -c 'echo "127.0.0.1 api.stripe.com" >> /etc/hosts'
openssl req -x509 -newkey rsa:2048 -nodes -days 2 -keyout /tmp/key.pem -out /tmp/crt.pem -subj /CN=api.stripe.com -addext subjectAltName=DNS:api.stripe.com 2>/dev/null
sudo python3 "$1" & sleep 2
export SSL_CERT_FILE=/tmp/crt.pem INGESTR_DISABLE_TELEMETRY=true DISABLE_TELEMETRY=true
run() { # binary table
  rm -f /tmp/o.db; sudo rm -f /tmp/req.log
  "/tmp/$1" ingest --yes --source-uri 'stripe://?api_key=sk_test_fake' --source-table "$2" --dest-uri sqlite:////tmp/o.db --dest-table main.invoice > /tmp/out.txt 2>&1; code=$?
  echo "== $1, $2: exit $code"; grep -i 'error\|completed' /tmp/out.txt | tail -3 | cut -c1-400
  sqlite3 -header /tmp/o.db "select id, total, json_array_length(lines,'\$.data') as n_lines, (select sum(json_extract(value,'\$.amount')) from json_each(lines,'\$.data')) as line_sum, json_extract(lines,'\$.has_more') as has_more from invoice order by id" 2>&1
  echo "requests: $(sort /tmp/req.log | uniq -c | tr '\n' ';')"
}
for t in invoice invoice:sync; do run main $t; run branch $t; done
echo "##### lines endpoint answers 500"; touch /tmp/fail
for t in invoice invoice:sync; do run main $t; run branch $t; done
