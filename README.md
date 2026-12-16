# ChatDistribuido
A proposta é desenvolver um chat descentralizado, sem autenticação por contas de usuário, proporcionando um ambiente simples e anônimo para a comunicação entre participantes


atualização feita na sala:

import threading, time, socket, os

def findIP ():
	s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
	s.connect(("8.8.8.8", 80))
	ip = s.getsockname()[0]
	s.close()
	return ip

MEU_IP = findIP()
HOST = "192.168.56.161"
TEMPO_INATIVO = 5	#segundos sem falar ate perguntar se esta online
TEMPO_RESPOSTA = 3	#segundos esperando a resposta antes de remover
BROADCAST = MEU_IP.rsplit(".",1)[0] + ".255"
SOL_SOCKET, SO_BROADCAST = socket.SOL_SOCKET, socket.SO_BROADCAST

socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
socket.bind( (MEU_IP,12000) )
socket.setsockopt(SOL_SOCKET, SO_BROADCAST, 1)

#lista de hosts: {ip: [apelido, ultimo_visto, ping_enviado_em]}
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
	global hosts 
	semaforoHosts.acquire()
	hosts[ip] = [nome, time.time(), None]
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
		
		#time.sleep(10)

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

		#qualquer mensagem recebida prova que o host esta vivo
		semaforoHosts.acquire()
		if endereco[0] in hosts:
			hosts[endereco[0]][1] = time.time()
			hosts[endereco[0]][2] = None
		semaforoHosts.release()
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
		elif comando == "PING":
			socket.sendto(f'#PONG#{relogio()}'.encode(), endereco)
		elif comando == "PONG":
			pass	#o ultimo_visto ja foi atualizado acima
		elif comando == "CHAT":
			semaforo.acquire()
			listaMensagens.append( (hosts.get(endereco[0], ["Fulano"])[0],mensagem) )
			semaforo.release()
			
			semaforoAtualizacao.acquire()
			atualizacao = True
			semaforoAtualizacao.release()

		hosts[endereco[0]][1] = time.time()
		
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
	global socket, hosts, listaMensagens, atualizacao, TEMPO_RESPOSTA
	while True:
		agora = time.time()
		remover = []
		for chave, valor in hosts.items():
			if agora - valor[1] > TEMPO_INATIVO:
				remover.append(chave)
				print(f"{valor[0]} Saiu")
			elif agora - valor[1] > TEMPO_RESPOSTA:
				try:
					socket.sendto(f'#PING#{relogio()}'.encode(), (chave,12000))
				except OSError:
					pass
		for chave in remover:
			hosts.pop(chave)
		time.sleep(1)


	'''
		pings = []
		removidos = []

		semaforoHosts.acquire()
		for ip, dados in list(hosts.items()):
			if dados[2] is None:
				if agora - dados[1] > TEMPO_INATIVO:
					dados[2] = agora	#perguntou se esta online
					pings.append(ip)
			elif agora - dados[2] > TEMPO_RESPOSTA:
				removidos.append(dados[0])	#nao respondeu: sai da lista
				del hosts[ip]
		semaforoHosts.release()

		for ip in pings:
			try:
				socket.sendto(f'#PING#{relogio()}'.encode(), (ip,12000))
			except OSError:
				pass

		for nome in removidos:
			semaforo.acquire()
			listaMensagens.append( ("Aviso", f'{nome} foi desconectado') )
			semaforo.release()

			semaforoAtualizacao.acquire()
			atualizacao = True
			semaforoAtualizacao.release()

		time.sleep(1)
	'''
		
apelido = input("Apelido: ").replace("#","").strip() or "Anonimo"

t1 = threading.Thread(target=imprimir)
t2 = threading.Thread(target=receber)
t3 = threading.Thread(target=enviar)
#t4 = threading.Thread(target=cordenadorBerkley)
t5 = threading.Thread(target=isAlive)
t1.start()
t2.start()
t3.start()
#t4.start()
t5.start()
anunciarEntrada()
