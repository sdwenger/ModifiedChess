import math, itertools, functools

class Activation:
    def __init__(self, fx, dydx):
        self.fx = fx
        self.dydx = dydx
    def __call__(self, *param):
        self.fx(*param)
        
ACTIVATIONS = {
    "ReLU":Activation(lambda x: max(0,x), lambda x: 1 if x>=0 else 0),
    "Leaky ReLU":Activation(lambda x: max(0.01*x,x), lambda x: 1 if x>=0 else 0.01),
    "Identity":Activation(lambda x:x, lambda x:1),
    "TanH":Activation(lambda x: math.tanh(x), lambda x: math.cosh(x)**-2
}

class Neuron:
    def __init__(self, bias, layer, address):
        self.bias = bias
        self.value = 0
        self.inqueue = []
        self.outsynapses = []
        self.insynapses = []
        self.layer, self.address = layer,address
        
    def evaluate(self):
        self.value = sum(self.inqueue)-self.bias
        self.inqueue = []
        
    def squish(self, number):
        if len(self.insynapses) == 0:
            return number
        elif len(self.outsynapses) == 0:
            return number
        else:
            return max(0.01*number,number)
    
    def squishprime(self, number):
        if len(self.insynapses) == 0:
            return 1
        elif len(self.outsynapses) == 0:
            return 1
        else:
            return 1 if number >= 0 else 0.01
    
    def receive(self, value):
        self.inqueue.append(value)
        
    def send(self):
        return self.squish(self.value)
        
class Synapse:
    def __init__(self, axon, dendrite, weight):
        axon.outsynapses.append(self)
        dendrite.insynapses.append(self)
        self.axon = axon
        self.dendrite = dendrite
        self.weight = weight
        
    def propogate(self):
        value = self.axon.send()*self.weight
        self.dendrite.receive(value)
        
class Network:
    def __init__(self, sizes, initWeights, initBiases):
        neuronlayers = []
        synapselayers = []
        for i in range(len(sizes)):
            neuronlayer = []
            neuronlayers.append(neuronlayer)
            if i != 0:
                synapselayer = []
                synapselayers.append(synapselayer)
            for j in range(sizes[i]):
                neuron = Neuron(initBiases[i][j], i,j)
                neuronlayer.append(neuron)
                if i != 0:
                    for k in range(sizes[i-1]):
                        synapselayer.append(Synapse(neuronlayers[i-1][k], neuron, initWeights[i-1][j][k]))
        self.neuronlayers = neuronlayers
        self.synapselayers = synapselayers
        
    def __call__(self, data):
        return self.evaluateInput(data)
        
    def evaluateInput(self, data):
        for i in range(len(data)):
            self.neuronlayers[0][i].receive(data[i])
            self.neuronlayers[0][i].evaluate()
        for i in range(len(self.neuronlayers)-1):
            for j in self.synapselayers[i]:
                j.propogate()
            for j in self.neuronlayers[i+1]:
                j.evaluate()
        return [i.send() for i in self.neuronlayers[-1]]
        
    def cost(self, trainingdata, detail=False):
        actual = [self(i[0]) for i in trainingdata]
        expected = [i[1] for i in trainingdata]
        costs = [tuple((i-j)**2 for i,j in zip(out,exp)) for out,exp in zip(actual, expected)]
        return costs if detail else functools.reduce(lambda x,y: tuple(i+j for i,j in zip(x,y)), costs)
        
    def trainInput(self, data, target, rate=0.01):
        output = self(data)
        for layer in reversed(self.neuronlayers):
            for address,neuron in enumerate(layer):
                if len(neuron.outsynapses) == 0: #output layer
                    neuron.delta = 2*(neuron.value - target[address]) * neuron.squishprime(neuron.value)
                else:
                    neuron.delta = sum([i.weight * i.dendrite.delta for i in neuron.outsynapses]) * neuron.squishprime(neuron.value)
        for layer in self.synapselayers:
            for synapse in layer:
                synapse.weight -= synapse.axon.value * synapse.dendrite.delta * rate
        for layer in self.neuronlayers:
            for neuron in layer:
                neuron.bias += neuron.delta * rate