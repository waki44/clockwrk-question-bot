import re, json, urllib.request, html
urls=["https://clockwrk.io/","https://clockwrk.io/services","https://clockwrk.io/book-a-call","https://clockwrk.io/referral","https://clockwrk.io/guides/","https://clockwrk.io/guides/white-label-web-development","https://clockwrk.io/guides/choosing-a-white-label-partner","https://clockwrk.io/guides/scale-agency-without-hiring","https://clockwrk.io/guides/subscription-vs-freelancer-vs-hiring","https://clockwrk.io/guides/pricing-white-label-work","https://clockwrk.io/guides/outsourcing-to-pakistan","https://clockwrk.io/guides/ai-services-for-agencies","https://clockwrk.io/guides/non-technical-founder-mvp","https://clockwrk.io/guides/unlimited-requests-explained","https://clockwrk.io/terms","https://clockwrk.io/privacy","https://clockwrk.io/cookies"]
pages=[]
for u in urls:
    req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 clockwrk-bot-trial'})
    raw=urllib.request.urlopen(req,timeout=30).read().decode('utf-8','ignore')
    raw=re.sub(r'<script.*?</script>',' ',raw,flags=re.S|re.I)
    raw=re.sub(r'<style.*?</style>',' ',raw,flags=re.S|re.I)
    title=re.search(r'<title>(.*?)</title>',raw,re.S|re.I)
    text=re.sub(r'<[^>]+>','\n',raw)
    text=html.unescape(text)
    lines=[re.sub(r'\s+',' ',l).strip() for l in text.splitlines()]
    lines=[l for l in lines if len(l)>2]
    # dedupe consecutive
    out=[]
    for l in lines:
        if not out or out[-1]!=l: out.append(l)
    pages.append({'url':u,'title':html.unescape(title.group(1).strip()) if title else u,'text':'\n'.join(out)})
    print(u, len(out), 'lines', len(pages[-1]['text']), 'chars')
json.dump(pages,open('/home/hatch/workspace/clockwrk-bot/pages.json','w'),indent=1)
print('total chars',sum(len(p['text']) for p in pages))
