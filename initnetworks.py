import clientlogic, sys, itertools, math, random

sizes = [397,512,512,1]

if ("-c" in sys.argv):
    count = int(sys.argv[sys.argv.index("-c")+1])
else:
    count = 1

def normalrandom():
    return (-2*math.log(random.random()))**0.5*math.cos(2*math.pi*random.random())

def genweights(sizearray):
    weights = [[[normalrandom()*(2/sendercnt)**0.5 for i in range(sendercnt)] for j in range(receivercnt)] for sendercnt,receivercnt in itertools.pairwise(sizearray)]
    for i in weights[-1]:
        for j in i:
            j /= 2
    return weights
    
prevaiparams = open("aiparams.txt")
prevai = eval(prevaiparams.read())
prevaiparams.close()

addoncount = count - len(prevai)
aiparamfile = open("aiparams.txt","w")
aiparams = prevai + [genweights(sizes) for i in range(addoncount)]

aiparamfile.write(str(aiparams))

def close(params, receiver):
    print(params)
    receiver.close()

if ("-p" in sys.argv):
    port = int(sys.argv[sys.argv.index("-p")+1])
    receivers = []
    for i in range(count):
        receiver = clientlogic.Receiver(port, {"NEWUSER":close})
        receivers.append(receiver)
        receiver.sock.send(bytes('NEWUSER\r\nai%s\r\nai%s\r\n\r\n'%(i,i), "UTF-8"))
    while any(not i.closed for i in receivers):
        pass