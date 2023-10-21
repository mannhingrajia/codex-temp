import subprocess
import atexit
import time
import webbrowser


def run_command(command):
    process = subprocess.Popen(command, shell=True)
    process.wait()


def post_script_tasks():
    run_command("docker compose stop")


if __name__ == "__main__":
    docker = "docker compose up --build -d"
    plane = "python plane/plane.py"
    gamergui = "python gamer-gui/main.py"
    icarus_url = "http://localhost:3000/"

    atexit.register(post_script_tasks)

    run_command(docker)
    subprocess.Popen(plane, shell=True)
    time.sleep(5)
    subprocess.Popen(gamergui, shell=True)
    time.sleep(5)
    webbrowser.open(icarus_url)
    while True:
        time.sleep(1)
