import json
T='''l1 Up to a hundred metric tons, on one little coin.
l2 Twelve coins, every second.
l3a This is a US Mint press.
l3b Let's slow it down, and follow one disc.
l4 It's punched from a long strip of metal, flat and blank.
l5a Heat makes it soft.
l5b Then a grooved wheel squeezes the edge, and up comes a rim.
l6a Now it drops into a steel ring.
l6b One die below, one above.
l7 Here it comes.
l8a Nothing melts.
l8b But solid metal flows, into every line.
l9a The ring shapes the edge.
l9b A US quarter gets a hundred nineteen ridges.
l10 Then it's out. Blink, and you missed one.
l11a Now, the money.
l11b In fiscal twenty twenty-five, a quarter cost about fourteen and a half cents to make.
l12 The Federal Reserve pays the Mint the full twenty-five cents.
l13 That's about ten cents extra, and extra like that goes to the US Treasury.
l14a But a nickel cost over thirteen cents.
l14b So every nickel lost about eight.
l15a Canada strikes its everyday coins in Winnipeg, mostly from steel.
l15b So a magnet grabs a newer Canadian quarter, but not an American one.
l16a And your change jar? Some counting machines keep about three cents of every quarter.
l16b Ask your bank first.
l17 Next time, the towers that carry market prices from Chicago to New Jersey, faster than fiber cable.'''
L=[dict(id=r.split(' ',1)[0],text=r.split(' ',1)[1],voice='am_fenrir+am_michael',speed=1.07) for r in T.split('\n')]
json.dump(L,open('code/lines.json','w'),indent=1);print(len(L),sum(len(x['text'].split()) for x in L))
