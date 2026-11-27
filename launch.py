"""Windows-friendly verified launcher for the recovered loopback server."""
from pathlib import Path
from threading import Timer
from http.server import ThreadingHTTPServer
import sys,webbrowser
import server
def main(inspect=False):
    server.verify_installation()
    server.init(str(server.ROOT/'atlas.sqlite3'))
    if inspect:
        name=input('Existing character to grant inspection access for this server run: ').strip()
        if not server.DB.execute('SELECT 1 FROM accounts WHERE username=?',(name,)).fetchone():
            raise ValueError('Create the character in the regular game first, then run inspection again.')
        server.INSPECTORS.add(name.casefold())
    with ThreadingHTTPServer(('127.0.0.1',8765),server.Handler) as http:
        address='http://127.0.0.1:8765/'
        print('Nine Realms is running at '+address+'  Close this window to stop.',flush=True)
        Timer(.5,webbrowser.open,args=[address]).start()
        try:http.serve_forever()
        except KeyboardInterrupt:pass
        finally:
            with server.LOCK:
                for player in list(server.ACTIVE.values()):server.save(player)
                server.DB.close()
if __name__=='__main__':
    try:main('--inspect' in sys.argv)
    except (ValueError,OSError) as error:
        print('Could not start Nine Realms:',error)
        if isinstance(error,OSError):print('If the port is in use, close the earlier Nine Realms server and try again.')
        sys.exit(1)
