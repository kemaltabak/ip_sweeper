import subprocess
import ipaddress
import concurrent.futures
import socket

def ping_host(ip):
    try:
        result = subprocess.run(["ping", "-c", "1", "-W", "1", str(ip)],
                                stdout=subprocess.DEVNULL)
        if result.returncode == 0:
            try:
                hostname = socket.gethostbyaddr(str(ip))[0]
            except socket.herror:
                hostname = "Hostname not found"
            return str(ip), hostname
    except Exception:
        pass
    return None

def main():
    subnet = input("Enter the target IP block (example: 192.168.1.0/24): ").strip()

    try:
        network = ipaddress.ip_network(subnet, strict=False)
    except ValueError:
        print("Invalid IP block format!")
        return

    print(f"\n{len(list(network.hosts()))} Scanning IP address...\n")

    alive_hosts = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
        futures = {executor.submit(ping_host, ip): ip for ip in network.hosts()}
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            if result:
                ip, hostname = result
                print(f"[+] Active: {ip} - {hostname}")
                alive_hosts.append((ip, hostname))

    # Sonuçları dosyaya yaz
    with open("alive_hosts.txt", "w") as f:
        for ip, hostname in alive_hosts:
            f.write(f"{ip} - {hostname}\n")

    print("\n✅ Scan completed.")
    print(f"🎯 Total number of active IPs: {len(alive_hosts)}")
    print("📁 Results 'alive_hosts.txt' saved in file.")

if __name__ == "__main__":
    main()
