#!/usr/bin/env python

"""exp1 topology example:

h1 --- r1 --- r2 --- h3
       |
       h2

"""

from mininet.net import Mininet
from mininet.node import Controller, RemoteController, OVSController
from mininet.node import CPULimitedHost, Host, Node
from mininet.node import OVSKernelSwitch, UserSwitch
from mininet.cli import CLI
from mininet.topo import Topo
from mininet.log import setLogLevel, info

class exp1Topo(Node):
    "A Node with IP forwarding enabled."

    # pylint: disable=arguments-differ
    def config(self, **params):
        super(exp1Topo, self).config(**params)
        # Enable forwarding on the router
        self.cmd('sysctl net.ipv4.ip_forward=1')
        self.cmd('ip route del 10.0.0.0/8')

    def terminate(self): 
        self.cmd('sysctl net.ipv4.ip_forward=0')
        super(exp1Topo, self).terminate()

#define experiment 1's network topology (example shown @ top of file)
class NetworkTopo(Topo):

    # pylint: disable=arguments-differ
    def build(self, **_opts):
        #create routers and hosts
        r1 = self.addNode('r1', cls=exp1Topo, ip=None)

        h1 = self.addHost('h1', ip='10.0.0.1/24',
                          defaultRoute='via 10.0.0.3')
        h2 = self.addHost('h2', ip='10.0.3.2/24',
                          defaultRoute='via 10.0.3.4')

        r2 = self.addNode('r2', cls=exp1Topo, ip=None)

        h3 = self.addHost('h3', ip='10.0.2.2/24',
                          defaultRoute='via 10.0.2.1')
        
        # add proper links between hosts and routers
        # h1 <-> r1 (r1:10.0.0.3)
        self.addLink(h1, r1,
                     intfName1='h1-eth0', intfName2='r1-eth0',
                     params2={'ip': '10.0.0.3/24'})

        # h2 <-> r1 (r1:10.0.3.4)
        self.addLink(h2, r1,
                     intfName1='h2-eth0', intfName2='r1-eth2',
                     params2={'ip': '10.0.3.4/24'})

        # r1 <-> r2 (10.0.1.1/24 <-> 10.0.1.2/24)
        self.addLink(r1, r2,
                     intfName1='r1-eth1', params1={'ip': '10.0.1.1/24'},
                     intfName2='r2-eth0', params2={'ip': '10.0.1.2/24'})

        # h3 <-> r2 (r2:10.0.2.1)
        self.addLink(h3, r2,
                     intfName1='h3-eth0', intfName2='r2-eth1',
                     params2={'ip': '10.0.2.1/24'})
    
def run():
    "Test Network Topology"
    topo = NetworkTopo()
    net = Mininet(topo=topo, waitConnected=True)
    net.start()
    info('*** Starting Experiment 1:\n')
    info('*** Adding Routes\n')
    r1 = net['r1']
    r2 = net['r2']
    r1.cmd('ip route del 10.0.0.0/8')
    r2.cmd('ip route del 10.0.0.0/8')
    r1.cmd('ip route add 10.0.2.0/24 via 10.0.1.2')
    r2.cmd('ip route add 10.0.0.0/24 via 10.0.1.1') 
    r2.cmd('ip route add 10.0.3.0/24 via 10.0.1.1')

    info('*** Testing connectivity\n')
    net.pingAll()

    CLI(net)
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')

    run()
