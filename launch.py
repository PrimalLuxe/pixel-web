"""Windows-friendly verified launcher for the recovered loopback server."""
from pathlib import Path
from threading import Timer
from http.server import ThreadingHTTPServer
from contextlib import contextmanager
import errno,os,sys,webbrowser
import server
@contextmanager
def save_lock(path):
    with open(path,'a+b') as lock:
        if not lock.tell():
            lock.write(b'0')
            lock.flush()
        lock.seek(0)
        try:
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError as error:
            raise ValueError('This game folder already has a running launcher. Close it before restarting.') from error
        yield

def bind_local(port=8765):
    try:
        return ThreadingHTTPServer(('127.0.0.1',port),server.Handler)
    except OSError as error:
        if error.errno!=errno.EADDRINUSE:raise
        return ThreadingHTTPServer(('127.0.0.1',0),server.Handler)

def main(inspect=False):
    if sys.version_info<(3,10):raise ValueError('Python 3.10 or newer is required.')
    server.verify_installation()
    server.init(str(server.ROOT/'atlas.sqlite3'))
    if inspect:
        name=input('Existing character to grant inspection access for this server run: ').strip()
        if not server.DB.execute('SELECT 1 FROM accounts WHERE username=?',(name,)).fetchone():
            raise ValueError('Create the character in the regular game first, then run inspection again.')
        server.INSPECTORS.add(name.casefold())
    with bind_local() as http:
        address=f'http://127.0.0.1:{http.server_port}/'
        print('Nine Realms is running at '+address+'  Close this window to stop.',flush=True)
        Timer(.5,webbrowser.open,args=[address]).start()
        try:http.serve_forever()
        except KeyboardInterrupt:pass
        finally:
            with server.LOCK:
                for player in list(server.ACTIVE.values()):server.save(player)
                server.DB.close()
if __name__=='__main__':
    try:
        with save_lock(server.ROOT/'atlas.sqlite3.lock'):main('--inspect' in sys.argv)
    except (ValueError,OSError) as error:
        print('Could not start Nine Realms:',error)
        if isinstance(error,OSError):print('If the port is in use, close the earlier Nine Realms server and try again.')
        sys.exit(1)
