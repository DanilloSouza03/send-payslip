import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import os

def get_email_html(collaborator_name, month, year):
    display_month = str(month)
    display_year = str(year)
    return f"""
    <html>
    <body style="font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px;">
        <div style="max-width: 600px; background-color: #ffffff; padding: 20px; border-radius: 8px; box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1); margin: auto;">
            <h2 style="color: #333; text-align: center;">Holerite Disponível - {display_month}/{display_year}</h2>
            <p style="color: #555;">Prezado(a) <strong>{collaborator_name}</strong>,</p>
            <p style="color: #555;">Segue anexo o seu holerite referente a {display_month} de {display_year}.</p>
            <div style="margin: 20px 0;">
                <p style="font-size: 14px; color: #777;">Atenciosamente,</p>
                <p style="font-size: 14px; color: #777;">Departamento Pessoal</p>
            </div>
        </div>
        <p style="font-size: 10px; color: #999; text-align: center; margin: 20px 26%;">
        <strong>Importante:</strong> Este e-mail foi enviado automaticamente. Caso haja qualquer divergência nas informações, favor entrar em contato com o setor responsável.
        </p>
    </body>
    </html>
    """

def send_emails(smtp_config, collaborators, year, month, holerites_dir):

    log = []
    emails_sent_count = 0
    errors_count = 0

    log.append("Iniciando processo de envio de e-mails...")
    log.append(f"Pasta esperada dos holerites individuais: {holerites_dir}")

    try:
        if not os.path.exists(holerites_dir):
            raise FileNotFoundError(f"Diretório de holerites '{holerites_dir}' não encontrado. Execute a etapa de separação de PDF primeiro.")

        log.append(f"Configurando transporter SMTP para {smtp_config['host']}:{smtp_config['port']}")
        
        server = smtplib.SMTP(smtp_config['host'], smtp_config['port'])
        server.set_debuglevel(0) 

        if smtp_config.get('use_tls', True):
            server.starttls()
            log.append("TLS iniciado.")
        
        server.login(smtp_config['username'], smtp_config['password'])
        log.append("Conexão SMTP verificada e login realizado com sucesso.")

        log.append(f"Iniciando envio para {len(collaborators)} colaboradores...")
        for collaborator in collaborators:
            name = collaborator['name']
            recipient_email = collaborator['email']
            
            safe_file_name = "".join([c for c in name if c.isalnum() or c in (' ', '.', '_', '-')]).strip()
            safe_file_name = safe_file_name.replace(' ', '_') + '.pdf'
            pdf_file_path = os.path.join(holerites_dir, safe_file_name)

            log.append(f"--- Processando {name} ({recipient_email}) ---")
            log.append(f"Verificando arquivo: {pdf_file_path}")

            try:
                if not os.path.exists(pdf_file_path):
                    raise FileNotFoundError(f"Arquivo PDF '{pdf_file_path}' não encontrado para {name}.")

                msg = MIMEMultipart()
                msg['From'] = f"Departamento Pessoal <{smtp_config['username']}>"
                msg['To'] = recipient_email
                msg['Subject'] = f"Holerite {month}/{year} - {name}"

                msg.attach(MIMEText(get_email_html(name, month, year), 'html'))

                with open(pdf_file_path, "rb") as f:
                    attach = MIMEApplication(f.read(), _subtype="pdf")
                    attach.add_header('Content-Disposition', 'attachment', filename=f"{name}_Holerite_{month}_{year}.pdf")
                    msg.attach(attach)

                server.send_message(msg)
                log.append(f"E-mail enviado com sucesso para {name}.")
                emails_sent_count += 1

            except FileNotFoundError as fnf_error:
                errors_count += 1
                log.append(f"ERRO: {fnf_error}. E-mail não enviado para {name}.")
            except Exception as e:
                errors_count += 1
                log.append(f"ERRO ao processar/enviar para {name}: {e}")
                print(f"Erro ao enviar e-mail para {name}: {e}")
        
        server.quit()
        log.append("Conexão SMTP encerrada.")

    except FileNotFoundError as fnf_error:
        errors_count += 1
        log.append(f"ERRO GERAL no processo de envio: {fnf_error}")
        print(f"Erro geral em sendEmails: {fnf_error}")
    except smtplib.SMTPAuthenticationError as auth_error:
        errors_count += 1
        log.append(f"ERRO SMTP de autenticação: {auth_error}. Verifique usuário e senha.")
        print(f"Erro de autenticação SMTP: {auth_error}")
    except smtplib.SMTPConnectError as conn_error:
        errors_count += 1
        log.append(f"ERRO SMTP de conexão: {conn_error}. Verifique host e porta.")
        print(f"Erro de conexão SMTP: {conn_error}")
    except Exception as e:
        errors_count += 1
        log.append(f"ERRO GERAL no processo de envio: {e}")
        print(f"Erro geral em sendEmails: {e}")
    finally:
        log.append("--- Resumo do Envio ---")
        log.append(f"Total de colaboradores na lista: {len(collaborators)}")
        log.append(f"E-mails enviados com sucesso: {emails_sent_count}")
        log.append(f"Falhas (arquivo não encontrado ou erro no envio): {errors_count}")
        log.append("Processo de envio de e-mails concluído.")

    return {'log': log, 'errors_count': errors_count}