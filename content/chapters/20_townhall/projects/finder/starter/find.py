import argparse

parser = argparse.ArgumentParser()
parser.add_argument("word")
parser.add_argument("file")
args = parser.parse_args()
print(args)
