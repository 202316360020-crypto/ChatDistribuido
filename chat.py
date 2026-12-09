import threading, time, socket, os

def findIP ():
	s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
	s.connect(("8.8.8.8", 80))
	ip = s.getsockname()[0]
	s.close()
	return ip

MEU_IP = findIP()
HOST = "192.168.56.161" 

socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
socket.bind( (MEU_IP,12000) )

semaforo = threading.BoundedSemaphore(1)
semaforoAtualizacao = threading.BoundedSemaphore(1)
ajuste = 0
listaMensagens = []
atualizacao = True

diferencaBerkley = 0

def relogio ():
	global ajuste
	return time.time() + ajuste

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
		mensagem, endereco = socket.recvfrom(2048)
		mensagem, comando , relogioRecebido = mensagem.decode().rsplit("#",2)
		
		#necessario ajuste de lamport
		diferenca = float(relogioRecebido) - relogio()
		if diferenca > 0:
			ajuste = diferenca  + 1

		if comando == "BERKLEY":
			socket.sendto(f'{diferenca}#DIFERENCA#{relogio()}'.encode(), (HOST,12000))
		elif comando == "DIFERENCA":
			diferencaBerkley = float(mensagem)
		elif comando == "CHAT":
			semaforo.acquire()
			listaMensagens.append( ("Fulano",mensagem) )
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

		socket.sendto(f'{mensagem}#CHAT#{relogio()}'.encode(), (HOST,12000))
		
		semaforoAtualizacao.acquire()
		atualizacao = True
		semaforoAtualizacao.release()

def isAlive ():
	return x

t1 = threading.Thread(target=imprimir)
t2 = threading.Thread(target=receber)
t3 = threading.Thread(target=enviar)
t4 = threading.Thread(target=cordenadorBerkley)
t1.start()
t2.start()
t3.start()
t4.start()
