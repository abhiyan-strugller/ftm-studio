import json
T=[("L1","Storm messing with your flight today? Don't hit cancel! Not yet.",1.06),
("L2","Today is the busiest flying day of the Christmas rush. More than forty-nine thousand flights, just in the U.S.",1.13),
("L3","And a big winter storm is heading right into it. Hundreds of flights are already cancelled.",1.1),
("L4","Here's the catch. If you cancel a non-refundable ticket, and the plane still flies, the airline doesn't owe you a refund.",1.1),
("L5","But if the airline cancels, and you don't go, they owe you your money back. Even for weather.",1.06),
("L6","They may offer a travel credit. You can say no. Take it, and the cash is usually gone.",1.07),
("L7","In Canada, if it's weather, the airline gets forty-eight hours to find you another seat. If it can't, you can pick the refund.",1.12),
("L8","So check your flight first. Still flying, but you can't go? Cancel before takeoff, or you could lose the credit too.",1.08),
("L9","So, credit or cash? Which one would you take?",1.02)]
json.dump([dict(id=a,text=b,voice="am_michael",speed=c) for a,b,c in T],open('code/lines.json','w'),indent=0)
