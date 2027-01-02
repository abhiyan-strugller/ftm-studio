import json
T='''l1 Every second it's open, about fifty-eight million dollars changes hands in here.
l2 And none of it moves.
l3a This is Fedwire.
l3b The Federal Reserve Banks run it.
l4a Banks once shipped gold or cash to settle up.
l4b In nineteen eighteen, the Fed moved that to Morse code.
l5a Now, follow one payment.
l5b You're buying a house, so you wire sixty thousand dollars.
l6 Here's the trick. Your bank has a bank account too, at the Fed.
l7a So it sends one message.
l7b Take sixty thousand from us. Give it to them.
l8a One number rolls down.
l8b The other rolls up.
l9a Same amount. Same moment.
l9b That was the whole trip.
l10 Every payment goes alone. About eleven every second.
l11 Half of them are around eighteen thousand dollars, or less.
l12 The biggest one allowed? One cent under ten billion.
l13 In seven working days, it handles more than America's economy makes in a year.
l14a Your bank may charge you twenty-five dollars.
l14b The Fed usually charges your bank under one dollar.
l15 Canada has its own, called Lynx.
l16 And between the banks, there is no undo button.
l17a So before you wire, call a number you already trust.
l17b Never one from the email.
l18 Something wrong? Call your bank right away.
l19 On a working day, about five billion dollars changes hands in a video this long.
l20 Next time, the machine that stamps twelve coins every second.'''
L=[dict(id=r.split(' ',1)[0],text=r.split(' ',1)[1],voice='am_fenrir+am_michael',speed=1.03) for r in T.split('\n')]
json.dump(L,open('code/lines.json','w'),indent=1)
