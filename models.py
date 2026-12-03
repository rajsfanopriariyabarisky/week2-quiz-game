def read_int_in_range(prompt: str, min_val: int, max_val: int) -> int:
    while True:
        raw = input(prompt).strip()
        if not raw:
            print("Input tidak boleh kosong. Masukkan angka yang valid.")
            continue
        try:
            value = int(raw)
        except ValueError:
            print(f"Input '{raw}' bukan angka. Masukkan angka {min_val} sampai {max_val}.")
            continue
        if value < min_val or value > max_val:
            print(f"Pilihan di luar rentang. Masukkan angka {min_val} sampai {max_val}.")
            continue
        return value