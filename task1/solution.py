def solution(rules):

    successor = {}
    predecessor = {}
    letters = set()
    for rule in rules :
        a,b = rule.split(">")
        if a in successor and successor[a] != b:
           return "IMPOSSIBLE"

        if b in predecessor and predecessor[b] != a:
            return "IMPOSSIBLE"

        letters.add(a)
        letters.add(b)


        successor.update({a :  b})
        predecessor.update({b : a})

   



    start_letter = []

    for letter in letters :
        
        if letter not in predecessor:
            start_letter.append(letter)

    if len(start_letter) != 1:
                return "IMPOSSIBLE"

    

    current = start_letter[0]
    word = ""

    while current is not None:
         word += current
         current = successor.get(current)

    if len(word) != len(letters):
        return "IMPOSSIBLE"

    
    return word

print(solution(["P>E", "E>R", "R>U"]))
print(solution(["I>N", "A>I", "P>A", "S>P"]))
print(solution(["A>B", "A>B"]))