import re
import sys

# Read one line from stdin (paragraph of words)
text = sys.stdin.read().strip()

# Split into "words" by non-alphanumeric boundaries (keep letters and numbers)
# This handles punctuation and multiple spaces gracefully.
raw_words = re.findall(r"[A-Za-z0-9]+", text)

seen = set()          # to avoid duplicates
palindromes = []      # to preserve insertion order

for w in raw_words[:100]:  # respect the "max 100 words" instruction
    w_lower = w.lower()
    # A word is a palindrome if it equals its reverse
    if w_lower == w_lower[::-1]:
        if w_lower not in seen:
            seen.add(w_lower)
            palindromes.append(w)  # keep original casing in output

# Print the result according to the spec
if palindromes:
    print(' '.join(palindromes))
else:
    print(0)
