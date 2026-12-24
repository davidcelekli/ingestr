import subprocess, sys
P='pkg/source/stripe/stripe.go'; O=open(P).read()
B={
 'no limit': ('		params.Limit = stripe.Int64(int64(defaultBatchSize))\n		params.StartingAfter = stripe.String(cursor)\n\n		iter := invoice.ListLines','		params.StartingAfter = stripe.String(cursor)\n\n		iter := invoice.ListLines'),
 'no cursor': ('		params.StartingAfter = stripe.String(cursor)\n\n		iter := invoice.ListLines','		iter := invoice.ListLines'),
 'one follow-up only': ('			data = append(data, item)\n		}\n','			data = append(data, item)\n		}\n		hasMore = false\n'),
 'partial invoice on error': ('			return fmt.Errorf("failed to fetch lines for invoice %s: %w", invoiceID, err)','			return nil'),
 'events skips 403/404': ('completeInvoiceLines(fetchCtx, obj); err != nil {\n','completeInvoiceLines(fetchCtx, obj); err != nil {\n						if isUnreadableObjectErr(err) {\n							continue\n						}\n'),
 'has_more stays true': ('	lines["has_more"] = false\n',''),
 'events mode not fixed': ('if tableName == "invoice" {','if tableName == "invoice_x" {'),
 'list mode not fixed': ('completeInvoiceLines(ctx, inv); err','completeInvoiceLines(ctx, map[string]interface{}{"id": inv["id"]}); err'),
 'always asks': ('	if !hasMore {\n		return nil\n	}\n\n	invoiceID','	hasMore = true\n\n	invoiceID'),
 'background context': ('		params.Context = ctx\n		params.Limit = stripe.Int64(int64(defaultBatchSize))\n		params.StartingAfter','		params.Context = context.Background()\n		params.Limit = stripe.Int64(int64(defaultBatchSize))\n		params.StartingAfter'),
}
bad=0
for n,(a,b) in B.items():
    assert O.count(a)==1,(n,O.count(a))
    open(P,'w').write(O.replace(a,b))
    r=subprocess.run(['go','test','-count=1','-timeout','60s','-run','InvoiceLines','./pkg/source/stripe'],capture_output=True,text=True)
    out=r.stdout+r.stderr
    st='BUILD FAILED' if 'build failed' in out else 'caught' if r.returncode else 'SURVIVED'
    bad+= st!='caught'
    print(f'{n}: {st}; failing: {out.count("    --- FAIL")}'+(' (timeout)' if 'panic: test timed out' in out else ''),flush=True)
    if st=='BUILD FAILED': print(out[:800])
open(P,'w').write(O); sys.exit(bad)
