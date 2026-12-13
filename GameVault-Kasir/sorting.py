# Sorting (urut dari kecil ke besar)


# Insertion sort: data = [(day, sales), ...]
def insertion_sort(data):
    for i in range(1, len(data)):
        current = data[i]
        j = i - 1
        while j >= 0 and data[j][1] > current[1]:
            data[j + 1] = data[j]
            j = j - 1
        data[j + 1] = current



# Selection sort: data = [(supplier, price), ...]
def selection_sort(data):
    for i in range(len(data)):
        smallest = i
        for j in range(i + 1, len(data)):
            if data[j][1] < data[smallest][1]:
                smallest = j
        temp = data[i]
        data[i] = data[smallest]
        data[smallest] = temp



# Bubble sort: data = list of Employee (berdasarkan jam_kerja)
def bubble_sort(data):
    for i in range(len(data) - 1):
        for j in range(len(data) - 1 - i):
            if data[j].jam_kerja > data[j + 1].jam_kerja:
                temp = data[j]
                data[j] = data[j + 1]
                data[j + 1] = temp



# Merge sort: data = [(branch, stock), ...]
def merge_sort(data):
    if len(data) <= 1:
        return data
    middle = len(data) // 2
    left = merge_sort(data[:middle])
    right = merge_sort(data[middle:])
    result = []
    while len(left) > 0 and len(right) > 0:
        if left[0][1] <= right[0][1]:
            result.append(left.pop(0))
        else:
            result.append(right.pop(0))
    return result + left + right