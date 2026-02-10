import fitz
doc = fitz.open(r'C:\Users\ka903\Desktop\Projet option\Cahier_de_charge___Cvtheque_GRP6.pdf')
for page in doc:
    print(f'--- Page {page.number + 1} ---')
    print(page.get_text())
