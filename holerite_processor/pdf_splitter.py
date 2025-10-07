import os
import openpyxl
from pypdf import PdfReader, PdfWriter
import zipfile

def parse_collaborator_list(file_path):
    
    log = []
    collaborators = []
    try:
        log.append(f"Lendo arquivo de lista de colaboradores: {file_path}")
        workbook = openpyxl.load_workbook(file_path)
        sheet = workbook.active

        header = [cell.value.strip().lower() if cell.value else '' for cell in sheet[1]]
        name_index = header.index('nome') if 'nome' in header else -1
        email_index = header.index('email') if 'email' in header else -1

        if name_index == -1 or email_index == -1:
            raise ValueError("O arquivo da lista deve conter as colunas 'Nome' e 'Email'.")
        log.append("Colunas 'Nome' e 'Email' encontradas no cabeçalho.")

        for row_idx in range(2, sheet.max_row + 1):
            name = sheet.cell(row=row_idx, column=name_index + 1).value
            email = sheet.cell(row=row_idx, column=email_index + 1).value

            if name and email:
                collaborators.append({'name': str(name).strip(), 'email': str(email).strip()})
            else:
                log.append(f"Aviso: Linha {row_idx} ignorada (nome ou email ausente/inválido).")
        
        log.append(f"Lista parseada com {len(collaborators)} colaboradores válidos.")
        return {'collaborators': collaborators, 'log': log}

    except Exception as e:
        log.append(f"Erro ao parsear lista de colaboradores: {e}")
        raise Exception(f"Erro ao parsear lista de colaboradores: {e}", log) from e

def split_pdf_and_zip(pdf_path, collaborator_list_path, year, month):
    
    main_log = []
    output_dir = os.path.join("Holerites", str(year), str(month))
    main_log.append(f"Diretório de saída base: {output_dir}")

    try:
        parsed_data = parse_collaborator_list(collaborator_list_path)
        collaborators = parsed_data['collaborators']
        main_log.extend(parsed_data['log'])

        main_log.append(f"Lendo PDF: {pdf_path}")
        reader = PdfReader(pdf_path)
        num_pages = len(reader.pages)
        main_log.append(f"PDF carregado com {num_pages} páginas.")

        if not collaborators:
            raise ValueError("Nenhum colaborador válido encontrado na lista fornecida.")
        if num_pages != len(collaborators):
            raise ValueError(f"Número de páginas do PDF ({num_pages}) não corresponde ao número de colaboradores válidos na lista ({len(collaborators)}).")

        main_log.append(f"Garantindo que o diretório de saída exista: {output_dir}")
        os.makedirs(output_dir, exist_ok=True)

        main_log.append("Iniciando divisão do PDF...")
        for i, collaborator in enumerate(collaborators):
            collaborator_name = collaborator['name']
            safe_file_name = "".join([c for c in collaborator_name if c.isalnum() or c in (' ', '.', '_', '-')]).strip()
            safe_file_name = safe_file_name.replace(' ', '_') + '.pdf'
            output_pdf_path = os.path.join(output_dir, safe_file_name)

            writer = PdfWriter()
            writer.add_page(reader.pages[i])

            with open(output_pdf_path, "wb") as output_file:
                writer.write(output_file)
            main_log.append(f"Página {i + 1} ({collaborator_name}) salva em: {output_pdf_path}")
        main_log.append("Divisão do PDF concluída.")

        main_log.append("Criando arquivo ZIP...")
        zip_file_name = os.path.join(output_dir, f"Holerites_{year}_{month}.zip")
        with zipfile.ZipFile(zip_file_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, _, files in os.walk(output_dir):
                for file in files:
                    if file.endswith('.pdf'):
                        file_path = os.path.join(root, file)
                        zipf.write(file_path, os.path.relpath(file_path, output_dir))
                        main_log.append(f"Adicionado ao ZIP: {os.path.relpath(file_path, output_dir)}")
        main_log.append(f"Arquivo ZIP criado com sucesso: {zip_file_name}")

        return {'directory_path': output_dir, 'zip_file_path': zip_file_name, 'log': main_log}

    except Exception as e:
        main_log.append(f"Erro durante a divisão/zip: {e}")
        raise Exception(f"Erro em split_pdf_and_zip: {e}", main_log) from e
