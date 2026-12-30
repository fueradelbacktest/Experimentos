"""Ejecuta las seis pruebas en orden y deja las cifras en resultados.json. Los CSV van en ./datos o en la carpeta de la variable DATOS."""
import os,subprocess,sys
A=os.path.dirname(os.path.abspath(__file__))
for f in ('0_revisar_datos','1_stop','2_atr','3_complejidad','4_muestra','5a_bots','5b_carteras','6_datos_defectuosos'):
    print('==',f,flush=True); subprocess.run([sys.executable,os.path.join(A,f+'.py')],check=True)
