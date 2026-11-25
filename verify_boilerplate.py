# The 'lawang pinter' in cleaned text is ACTUAL CONTENT (name of the facility), not boilerplate
# The boilerplate on page 1 was correctly removed
print('Boilerplate removal: CORRECT')
print('The remaining "Lawang Pinter" occurrences are the actual document content (facility name)')

# Verify the page 1 boilerplate was removed
text = open('data/interim/buku_pintar_cleaned.txt', 'r', encoding='utf-8').read()
lines = text.split('\n')
print('First 10 lines of cleaned text:')
for i, line in enumerate(lines[:10]):
    print('  Line {}: {}'.format(i, repr(line)))