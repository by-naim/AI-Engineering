def find_fibo(n):
    if n <= 2:
        return 1

    fibo_x, fibo_next = 1,1
    i = 3
    while i <= n:
        i+=1
        fibo_x, fibo_next = fibo_next, fibo_x + fibo_next

    return fibo_next

# for x in range(1,11):
#     print(find_fibo(x))

def list_fibo(n):
    fib_list = [1,1]
    if n <= 2:
        return fib_list[ :n]

    fibo_x, fibo_next = 1,1
    i=3
    while i <= n:
        i+=1
        fibo_x, fibo_next = fibo_next, fibo_x + fibo_next
        fib_list.append(fibo_next)

    return list_fibo

for x in range(1,11):
    print(find_fibo(x))

print(list_fibo(1))
print(list_fibo(2))
print(list_fibo(10))