import sys
import os
import tempfile
import pathlib

import pysnooper.pysnooper as pys

def test_get_write_function_str():
    tmp = tempfile.NamedTemporaryFile(delete=False)
    tmp.close()
    try:
        write = pys.get_write_function(tmp.name)
        write("test string\n")
    finally:
        os.remove(tmp.name)

def test_get_write_function_pathlike():
    path = pathlib.Path(tempfile.NamedTemporaryFile(delete=False).name)
    try:
        write = pys.get_write_function(path)
        write("test pathlike\n")
    finally:
        if path.exists():
            path.unlink()

def test_get_write_function_stdout():
    write = pys.get_write_function(sys.stdout)
    write("test stdout\n")
