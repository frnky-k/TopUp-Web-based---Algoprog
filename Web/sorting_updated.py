def insertion_sort(data, key=None):
    """Mengurutkan data dengan Insertion Sort; hasilnya mengubah list asli."""
    if key is None:
        key = lambda item: item[1]

    for i in range(1, len(data)):
        current = data[i]
        j = i - 1

        # Geser elemen yang lebih besar satu posisi ke kanan.
        while j >= 0 and key(data[j]) > key(current):
            data[j + 1] = data[j]
            j -= 1

        data[j + 1] = current

    return data


def selection_sort(data, key=None):
    """Mengurutkan data dengan Selection Sort; hasilnya mengubah list asli."""
    if key is None:
        key = lambda item: item[1]

    for i in range(len(data)):
        smallest = i

        # Cari posisi nilai terkecil pada bagian list yang belum terurut.
        for j in range(i + 1, len(data)):
            if key(data[j]) < key(data[smallest]):
                smallest = j

        # Tukar hanya jika posisi nilai terkecil memang berbeda.
        if smallest != i:
            data[i], data[smallest] = data[smallest], data[i]

    return data


def bubble_sort(data, key=None):
    """Mengurutkan objek berdasarkan .hours secara default; mengubah list asli."""
    if key is None:
        key = lambda employee: employee.hours

    n = len(data)

    for i in range(n - 1):
        swapped = False

        # Elemen terbesar pada bagian yang diperiksa akan bergerak ke kanan.
        for j in range(n - 1 - i):
            if key(data[j]) > key(data[j + 1]):
                data[j], data[j + 1] = data[j + 1], data[j]
                swapped = True

        # Jika tidak ada pertukaran, data sudah terurut.
        if not swapped:
            break

    return data


def merge_sort(data, key=None):
    if key is None:
        key = lambda item: item[1]

    if len(data) <= 1:
        return data.copy()

    middle = len(data) // 2
    left = merge_sort(data[:middle], key)
    right = merge_sort(data[middle:], key)

    result = []
    left_index = 0
    right_index = 0

    # Gabungkan dua bagian yang sudah terurut tanpa pop(0).
    while left_index < len(left) and right_index < len(right):
        if key(left[left_index]) <= key(right[right_index]):
            result.append(left[left_index])
            left_index += 1
        else:
            result.append(right[right_index])
            right_index += 1

    
    result.extend(left[left_index:])
    result.extend(right[right_index:])

    return result
