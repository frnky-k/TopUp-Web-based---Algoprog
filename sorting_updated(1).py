"""
Kumpulan algoritma sorting (pengurutan dari nilai terkecil ke terbesar).

Format data:
- insertion_sort, selection_sort, merge_sort:
  list berisi tuple, misalnya ("Senin", 120) atau ("Supplier A", 5000).
  Secara default, pengurutan menggunakan elemen tuple indeks ke-1.
- bubble_sort:
  list berisi objek yang memiliki atribut .hours.
  Secara default, pengurutan menggunakan atribut hours.

Semua fungsi mengubah urutan list yang diberikan, kecuali merge_sort
yang mengembalikan list baru dan tidak mengubah list asli.
"""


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
    """
    Mengurutkan data dengan Merge Sort dan mengembalikan list baru.
    List asli tidak diubah.
    """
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

    # Tambahkan sisa elemen dari bagian yang belum habis.
    result.extend(left[left_index:])
    result.extend(right[right_index:])

    return result


if __name__ == "__main__":
    # Contoh 1: Insertion Sort - penjualan per hari.
    sales = [("Senin", 120), ("Rabu", 90), ("Selasa", 150)]
    print("Insertion Sort:", insertion_sort(sales.copy()))

    # Contoh 2: Selection Sort - harga dari setiap supplier.
    suppliers = [("Supplier A", 5000), ("Supplier B", 3500), ("Supplier C", 4200)]
    print("Selection Sort:", selection_sort(suppliers.copy()))

    # Contoh 3: Bubble Sort - jam kerja karyawan.
    class Employee:
        def __init__(self, name, hours):
            self.name = name
            self.hours = hours

        def __repr__(self):
            return f"{self.name} ({self.hours} jam)"

    employees = [
        Employee("Andi", 8),
        Employee("Budi", 5),
        Employee("Citra", 7),
    ]
    print("Bubble Sort:", bubble_sort(employees.copy()))

    # Contoh 4: Merge Sort - stok setiap cabang.
    branches = [("Cabang A", 25), ("Cabang B", 10), ("Cabang C", 18)]
    print("Merge Sort:", merge_sort(branches))
