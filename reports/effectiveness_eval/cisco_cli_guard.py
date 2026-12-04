"""Safety harness around the unmodified official console entry point."""
import os
import sys
from pathlib import Path
DATA = Path(r'D:\T3Work\projects\dcfa\dcfa-pilot-70').resolve()
def audit(event, args):
    if event == 'subprocess.Popen':
        allowed=Path(sys.prefix)/'Lib/site-packages/skill_scanner/core/cel/_bin/skill-scanner-cel-go-windows-amd64.exe'
        command=args[1]
        permitted=([str(allowed)]==command if isinstance(command,list) else command in {str(allowed),chr(34)+str(allowed)+chr(34)})
        if not permitted or (args[0] is not None and Path(args[0]).resolve()!=allowed.resolve()):
            raise PermissionError('sample or unapproved child execution forbidden')
    if event in {'socket.connect','socket.getaddrinfo','os.system','os.exec','os.spawn'}:
        raise PermissionError('Cisco experiment: network and child execution forbidden')
    if event == 'exec' and hasattr(args[0], 'co_filename'):
        p = Path(args[0].co_filename).resolve()
        if p.is_relative_to(DATA):
            raise PermissionError('sample execution forbidden')
    if event in {'open','os.scandir','os.listdir','os.remove','os.rename','os.mkdir','os.rmdir','os.chmod','os.utime'} and args and isinstance(args[0], (str,bytes,os.PathLike)):
        p=Path(os.fsdecode(args[0])).resolve()
        if p.is_relative_to(DATA):
            if not (p.is_relative_to(DATA/'pairs') or p==DATA/'pilot_inputs.json'):
                raise PermissionError('non-input dataset access forbidden')
            if event == 'open':
                mode=args[1];flags=args[2]
                if (isinstance(mode,str) and any(c in mode for c in 'wax+')) or (isinstance(flags,int) and flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)):
                    raise PermissionError('dataset write forbidden')
            elif event not in {'os.scandir','os.listdir'}:
                raise PermissionError('dataset mutation forbidden')
sys.dont_write_bytecode=True
sys.modules['yaml._yaml']=None  # Use PyYAML's bundled pure-Python fallback; C extension crashes on this host.
sys.addaudithook(audit)
from skill_scanner.cli.cli import main
sys.exit(main())

