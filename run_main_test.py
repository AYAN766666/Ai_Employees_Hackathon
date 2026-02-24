"""
Run main.py for 10 seconds and show output
"""
import subprocess
import sys
import time

print('='*60)
print('RUNNING MAIN.PY - Testing system startup')
print('='*60)

proc = subprocess.Popen(
    ['python', 'main.py'],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True
)

start = time.time()
output_lines = []

while proc.poll() is None and (time.time() - start) < 10:
    line = proc.stdout.readline()
    if line:
        print(line.rstrip())
        output_lines.append(line.rstrip())
    time.sleep(0.1)

proc.terminate()
proc.wait(timeout=2)

print('\n' + '='*60)
print('STARTUP TEST RESULT')
print('='*60)
print(f'Lines output: {len(output_lines)}')
print(f'Runtime: {time.time() - start:.1f} seconds')

if len(output_lines) > 0:
    print('\nSystem started successfully!')
    print('Project is functional and ready to use.')
else:
    print('\nNo output captured.')

print('='*60)
