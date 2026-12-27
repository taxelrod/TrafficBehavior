import numpy as np
import numpy.random as rndm
import matplotlib.pyplot as plt

# position is measured in km
# velocity is measured in km/hr
# time is measured in hr, printed as sec

class Driver:

    def __init__(self, position, velocity, typeA = False):
        self.position = position
        self.velocity = velocity
        self.typeA = typeA
        self.passed = False
        self.passer = False

    def advance(self, deltaT):
        self.oldposition = self.position
        self.position += self.velocity * deltaT

class DriverList:

    rng = rndm.default_rng()
    
    def __init__(self, nDrivers, roadLength, avgVelocity, velocitySpread, typeAprob):
        self.nDrivers = nDrivers
        self.roadLength = roadLength
        self.avgVelocity = avgVelocity
        self.velocitySpread = velocitySpread
        self.typeAprob = typeAprob
        self.time = 0
        
        self.drivers = []
        self.passTimes = np.zeros((nDrivers, nDrivers)) + np.inf
 
        for i in range(nDrivers):
            randPosition = roadLength * self.rng.random()  # km
            randVelocity = self.rng.normal(avgVelocity, avgVelocity*velocitySpread)
            if self.rng.random() < typeAprob:
                self.drivers.append(Driver(randPosition, randVelocity, typeA=True))
            else:
                self.drivers.append(Driver(randPosition, randVelocity, typeA=False))

        self.posVel = self.values()

    def advance(self, deltaT=None):

        for i in range(self.nDrivers):
            self.drivers[i].passed = False
            self.drivers[i].passer = False
            
        if deltaT is None:
            fudge = 1.2
            for i in range(self.nDrivers):
                for j in range(i+1, self.nDrivers):
                    self.passTimes[i,j] = (self.posVel[j,0] - self.posVel[i,0])/(self.posVel[i,1] - self.posVel[j,1])
            self.passTimes = np.where(self.passTimes<0, np.inf, self.passTimes)
            deltaT = np.amin(self.passTimes) * fudge
            firstPass = np.argmin(self.passTimes)
            #assert(firstPass >= 0)
            #print(firstPass)
            (passer, passee) = np.unravel_index(firstPass, self.passTimes.shape)
            self.drivers[passee].passed = True
            if self.drivers[passee].typeA == True:
                self.drivers[passee].velocity = self.drivers[passer].velocity
            self.drivers[passer].passer = True
            
            #print(self.passTimes)
            #print(passer, passee)
            #print(self.drivers[passer].position, self.drivers[passee].position)
            #print(self.drivers[passer].velocity, self.drivers[passee].velocity)
            #print(3600.0*deltaT) # sec
        
        self.deltaT = deltaT
        for i in range(self.nDrivers):
            self.drivers[i].advance(deltaT)
            self.time += deltaT

        self.posVel = self.values()


    def values(self):
        posVel = np.ndarray((self.nDrivers, 2))

        for i in range(self.nDrivers):
            posVel[i, 0] = self.drivers[i].position
            posVel[i, 1] = self.drivers[i].velocity

        return(posVel)

    def wrap(self):
        for i in range(self.nDrivers):
            self.drivers[i].position = self.drivers[i].position % self.roadLength
        
    def plot(self):
        plt.figure()
        for i in range(self.nDrivers):
            xold = self.drivers[i].oldposition
            yold = i
            x = self.drivers[i].position
            y = i
            if self.drivers[i].passed:
                plt.plot([xold,x], [yold,y], 'g')
                plt.plot([x], [y], 'g.')
            elif self.drivers[i].passer:
                plt.plot([xold,x], [yold,y], 'r')
                plt.plot([x], [y], 'r.')
            else:
                plt.plot([xold,x], [yold,y], 'b.')

    def velHist(self, nbins=20):
        title = 'N={} V={} Vsigma={} Density={} drivers/km TypeA={} Time={:.2f}'.format(self.nDrivers, self.avgVelocity, self.velocitySpread, self.nDrivers/self.roadLength, self.typeAprob, 3600*self.time)
        plt.figure()
        plt.suptitle(title, fontsize='medium')
        plt.hist(self.posVel[:,1], bins=nbins)
        plt.show()

    def driveOn(self, nSteps):
        for i in range(nSteps):
            self.advance();
            self.wrap()
        
        
        

        
                            

        
