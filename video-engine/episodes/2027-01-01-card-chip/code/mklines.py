import json,re
T='''l1 There are over fifteen billion of these tiny computers on Earth.
l2a One is hiding in your bank card.
l2b No battery.
l2c Right now, it's switched off.
l3a So what wakes it up?
l3b Let's buy a coffee.
l4 You tap. The reader makes a small magnetic field.
l5 A loop of wire in the plastic turns that into power.
l6a The gold square isn't the chip. It's the plug.
l6b The real chip is a tiny piece of silicon, underneath.
l7 The reader sends in the price, and a random number.
l8 The chip adds a counter, and a secret key that never leaves the card.
l9a Out comes a code, just for this coffee.
l9b One out of eighteen quintillion.
l10a Your bank has the same key. Same math.
l10b If they match, the card is real.
l11 You pull away, and the chip goes dark.
l12a The old stripe says the same thing every time.
l12b So a copy can pass for your card.
l13 The chip never gives the same answer twice.
l14 At US shops that switched to chips, Visa says copied-card fraud fell eighty-seven percent.
l15 But a US shop that can't read chips usually pays for the fakes.
l16 From April twenty twenty-seven, US banks can leave the stripe off new Mastercards.
l17 So in a store, tap or insert.
l18a But type your number online, and the chip never wakes up.
l18b So check your statements.
l19 Next time, the quiet system moving over four trillion dollars a day.'''
L=[]
for r in T.split('\n'):
    i,t=r.split(' ',1);t=re.sub(r'\bUS\b','U.S.',t) if i!='l15' else t;L.append(dict(id=i,text=t,voice='am_fenrir+am_michael',speed=1.03))
json.dump(L,open('code/lines.json','w'),indent=1)
