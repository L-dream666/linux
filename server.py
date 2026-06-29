import socket
import threading

# 服务器配置：绑定本地IP与端口
HOST = '0.0.0.0'  # 监听所有网卡接口
PORT = 12345
clients = []      # 存储所有客户端 socket 对象
nicknames = []    # 存储所有客户端的昵称

def broadcast(message, current_client):
    """
    将接收到的消息广播给除发送者之外的所有在线客户端 
    """
    for client in clients:
        if client != current_client:
            try:
                client.send(message)
            except Exception as e:
                # 若发送失败，说明连接已断开，执行清理
                remove_client(client)

def handle_client(client):
    """
    为每个客户端独立运行的线程，负责持续监听该客户端的消息 
    """
    while True:
        try:
            # 接收客户端发送的数据（最大1024字节）
            message = client.recv(1024)
            if message:
                broadcast(message, client)
            else:
                # 收到空消息说明客户端主动断开
                remove_client(client)
                break
        except Exception as e:
            # 异常断开
            remove_client(client)
            break

def remove_client(client):
    """
    清理断开连接的客户端资源
    """
    if client in clients:
        index = clients.index(client)
        clients.remove(client)
        client.close()
        nickname = nicknames[index]
        # 向其他用户广播该用户退出的消息
        exit_msg = f"【系统通知】{nickname} 退出了聊天室。".encode('utf-8')
        broadcast(exit_msg, None)
        nicknames.remove(nickname)
        print(f"[*] 客户端 {nickname} 断开连接，资源已释放。")

def main():
    """
    服务端主循环：监听并接受连接
    """
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # 允许重用本地地址和端口
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[*] Linux 高级编程聊天室服务端已启动，正在监听端口 {PORT}...")

    while True:
        # 阻塞等待客户端连接 
        client, address = server.accept()
        print(f"[*] 成功建立网络连接，来自: {str(address)}")

        # 协议交互：要求客户端提供昵称
        client.send('NICKNAME_REQUEST'.encode('utf-8'))
        nickname = client.recv(1024).decode('utf-8')
        
        nicknames.append(nickname)
        clients.append(client)

        print(f"[*] 客户端注册昵称: {nickname}")
        # 全局广播新用户加入 
        join_msg = f"【系统通知】欢迎 {nickname} 加入聊天室！".encode('utf-8')
        broadcast(join_msg, client)
        
        # 发送欢迎语给当前客户端 
        client.send("成功连接到 Linux 高级编程多人聊天室！\n--------------------------------".encode('utf-8'))

        # 启动多线程独立处理该客户端的输入 
        thread = threading.Thread(target=handle_client, args=(client,))
        thread.start()

if __name__ == "__main__":
    main()
