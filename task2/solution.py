from collections import deque

def rejected(timestamps,N,W):
    accepted = deque()
    rejected_indices =[]

    for i, t in enumerate(timestamps):
        while accepted and accepted[0] <= t - W:
            accepted.popleft()

        if len(accepted) < N:
            accepted.append(t)
        else:
            rejected_indices.append(i)
    
    return rejected_indices

def rejected_per_client(requests,N,W):
    accepted = {}
    rejected_indices = []

    for i, (client_id, t)in enumerate (requests):

        if client_id not in accepted:
            accepted[client_id] = deque()
        queue = accepted[client_id]

        while queue and queue[0] <= t - W:
            queue.popleft()

        if len(queue) < N:
            queue.append(t)
        else:
            rejected_indices.append(i)

    return rejected_indices


print(rejected_per_client([("a",1), ("b",1), ("a",2), ("a",3), ("b",3), ("a",7)],
    2, 5
))
print(rejected([1,1,1,2,3,4,5,6],3,3))