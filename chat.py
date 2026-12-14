import threading, time, socket, os

def findIP ():
	s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
	s.connect(("8.8.8.8", 80))
	ip = s.getsockname()[0]
	s.close()
	return ip

MEU_IP = findIP()
HOST = "192.168.56.161"
BROADCAST = MEU_IP.rsplit(".",1)[0] + ".255"
SOL_SOCKET, SO_BROADCAST = socket.SOL_SOCKET, socket.SO_BROADCAST

socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
socket.bind( (MEU_IP,12000) )
socket.setsockopt(SOL_SOCKET, SO_BROADCAST, 1)

#lista de hosts: {ip: [apelido, ultimo_visto]}
hosts = {}
semaforoHosts = threading.BoundedSemaphore(1)
apelido = ""

semaforo = threading.BoundedSemaphore(1)
semaforoAtualizacao = threading.BoundedSemaphore(1)
ajuste = 0
listaMensagens = []
atualizacao = True

diferencaBerkley = 0

def relogio ():
	global ajuste
	return time.time() + ajuste

def adicionarHost (ip, nome):
	semaforoHosts.acquire()
	hosts[ip] = [nome, time.time()]
	semaforoHosts.release()

def anunciarEntrada ():
	global socket, apelido, BROADCAST
	socket.sendto(f'{apelido}#ENTRAR#{relogio()}'.encode(), (BROADCAST,12000))

def cordenadorBerkley ():
	global socket, HOST
	while True:
		#enviar relogio para todos
		socket.sendto(f'#BERKLEY#{relogio()}'.encode(), (HOST,12000))
		#receber a diferenca de relogios
		time.sleep(2)
		#achar horario medio
		
		#enviar o ajuste
		
		time.sleep(10)

def imprimir ():
	global atualizacao, semaforoAtualizacao
	while True:
		if atualizacao:
			os.system("cls")
			print("====- Chat -====")
			for item in listaMensagens:
				print (f'{item[0]}: {item[1]}')
			print ("#: ", end='')
			semaforoAtualizacao.acquire()
			atualizacao = False
			semaforoAtualizacao.release()
		else:
			time.sleep(1)

def receber ():
	global listaMensagens, socket, atualizacao, ajuste, diferencaBerkley, HOST
	while True:
		try:
			mensagem, endereco = socket.recvfrom(2048)
		except ConnectionResetError:	#host que saiu (Windows)
			continue
		if endereco[0] == MEU_IP:	#ignora o proprio broadcast
			continue
		mensagem, comando , relogioRecebido = mensagem.decode().rsplit("#",2)
		
		#necessario ajuste de lamport
		diferenca = float(relogioRecebido) - relogio()
		if diferenca > 0:
			ajuste = diferenca  + 1

		if comando == "BERKLEY":
			socket.sendto(f'{diferenca}#DIFERENCA#{relogio()}'.encode(), (HOST,12000))
		elif comando == "DIFERENCA":
			diferencaBerkley = float(mensagem)
		elif comando == "ENTRAR":
			adicionarHost(endereco[0], mensagem)
			socket.sendto(f'{apelido}#APELIDO#{relogio()}'.encode(), endereco)
		elif comando == "APELIDO":
			adicionarHost(endereco[0], mensagem)
		elif comando == "CHAT":
			semaforo.acquire()
			listaMensagens.append( (hosts.get(endereco[0], ["Fulano"])[0],mensagem) )
			semaforo.release()
			
			semaforoAtualizacao.acquire()
			atualizacao = True
			semaforoAtualizacao.release()
		
def enviar ():
	global listaMensagens, socket, atualizacao, HOST
	while True:
		mensagem = input()
		
		semaforo.acquire()
		listaMensagens.append( ("Eu",mensagem) )
		semaforo.release()

		semaforoHosts.acquire()
		destinos = list(hosts)
		semaforoHosts.release()
		for ip in destinos:
			socket.sendto(f'{mensagem}#CHAT#{relogio()}'.encode(), (ip,12000))

		semaforoAtualizacao.acquire()
		atualizacao = True
		semaforoAtualizacao.release()

def isAlive ():
	return x

apelido = input("Apelido: ").replace("#","").strip() or "Anonimo"

t1 = threading.Thread(target=imprimir)
t2 = threading.Thread(target=receber)
t3 = threading.Thread(target=enviar)
t4 = threading.Thread(target=cordenadorBerkley)
t1.start()
t2.start()
t3.start()
t4.start()
anunciarEntrada()
