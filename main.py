import argparse
from dotenv import dotenv_values
from holerite_processor.pdf_splitter import split_pdf_and_zip, parse_collaborator_list
from holerite_processor.email_sender import send_emails

def main():
    parser = argparse.ArgumentParser(description="Automatiza a separação de holerites em PDF e envio por e-mail.")
    parser.add_argument("--pdf_path", required=True, help="Caminho para o arquivo PDF combinado dos holerites.")
    parser.add_argument("--collaborator_list_path", required=True, help="Caminho para o arquivo Excel com a lista de colaboradores.")
    parser.add_argument("--year", type=int, required=True, help="O ano de referência dos holerites (ex: 2023).")
    parser.add_argument("--month", type=int, required=True, help="O mês de referência dos holerites (ex: 1 para Janeiro, 12 para Dezembro).")
    parser.add_argument("--send_emails", action="store_true", help="Use esta flag para enviar os e-mails após a separação dos PDFs.")

    args = parser.parse_args()

    full_log = []

    try:
        split_result = split_pdf_and_zip(args.pdf_path, args.collaborator_list_path, args.year, args.month)
        full_log.extend(split_result['log'])
        holerites_output_dir = split_result['directory_path']
        
        for line in split_result['log']:
            print(line)
        print("\n" + "="*50 + "\n")

        if args.send_emails:
            print("Iniciando processo de envio de e-mails...\n")
            
            config = dotenv_values(".env")
            smtp_config = {
                'host': config.get('SMTP_HOST'),
                'port': int(config.get('SMTP_PORT', 587)),
                'username': config.get('SMTP_USERNAME'),
                'password': config.get('SMTP_PASSWORD'),
                'use_tls': config.get('SMTP_USE_TLS', 'True').lower() == 'true'
            }

            if not all([smtp_config['host'], smtp_config['username'], smtp_config['password']]):
                raise ValueError("Configurações SMTP (HOST, USERNAME, PASSWORD) não encontradas ou incompletas no arquivo .env.")

            parsed_collaborators_data = parse_collaborator_list(args.collaborator_list_path)
            collaborators_for_email = parsed_collaborators_data['collaborators']
            full_log.extend(parsed_collaborators_data['log'])

            email_result = send_emails(smtp_config, collaborators_for_email, args.year, args.month, holerites_output_dir)
            full_log.extend(email_result['log'])

            for line in email_result['log']:
                print(line)
            print("\n" + "="*50 + "\n")
            
            if email_result['errors_count'] > 0:
                print(f"AVISO: Houve {email_result['errors_count']} erros durante o envio de e-mails. Verifique o log acima.")
            else:
                print("Todos os e-mails foram enviados com sucesso!")

        else:
            print("Flag --send_emails não utilizada. E-mails não foram enviados.")
            print(f"Holerites separados e compactados em: {holerites_output_dir}")

    except Exception as e:
        print(f"\nERRO FATAL: {e}")
        if hasattr(e, 'args') and len(e.args) > 1 and isinstance(e.args[1], list):
            print("\n--- Log de Erro Detalhado ---")
            for line in e.args[1]:
                print(line)
        print("\nPor favor, corrija o problema e tente novamente.")
        exit(1)

if __name__ == "__main__":
    main()