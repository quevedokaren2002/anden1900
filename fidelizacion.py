from datos import LEVELS, STAMPS

def initial():
    return dict(balance=350, lifetime=350, stamps=['Mi primer viaje'], visits=1, events=['visita-demo'], history=[('Saldo inicial de demostración',350)], redemptions=[])

def level(points):
    return max((x for x in LEVELS if x[0]<=points), key=lambda x:x[0])

def award(wallet, event, amount, label, stamps=()):
    if event in wallet['events']: return False
    wallet['events'].append(event)
    wallet['balance']+=amount; wallet['lifetime']+=amount
    wallet['history'].append((label,amount))
    for stamp in stamps:
        if stamp not in wallet['stamps']: wallet['stamps'].append(stamp)
    if all(s in wallet['stamps'] for s in list(STAMPS)[:-1]) and 'El gran viajero' not in wallet['stamps']:
        wallet['stamps'].append('El gran viajero'); wallet['balance']+=200; wallet['lifetime']+=200; wallet['history'].append(('Colección completa',200))
    return True

def redeem(wallet, name, cost, token):
    if cost<=0 or wallet['balance']<cost or any(x['code']==token for x in wallet['redemptions']): return False
    wallet['balance']-=cost; wallet['history'].append((f'Canje: {name}',-cost)); wallet['redemptions'].append(dict(name=name,cost=cost,code=token)); return True
