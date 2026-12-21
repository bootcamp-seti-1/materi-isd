def ongkir(berat_kg, member):
    """Ongkos kirim kue.

    - berat harus lebih dari 0 dan paling banyak 20 kg, selain itu ValueError
    - sampai 1 kg: 10000; tiap kg tambahan (dibulatkan ke atas) 4000
    - member gratis ongkir untuk berat sampai 3 kg
    """
    if berat_kg <= 0 or berat_kg >= 20:
        raise ValueError("berat tidak valid")
    if member and berat_kg <= 3:
        return 0
    tambahan = -int(-(berat_kg - 1) // 1) if berat_kg > 1 else 0
    return 10000 + 4000 * tambahan
