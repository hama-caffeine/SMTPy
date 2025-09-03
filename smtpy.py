'''
SMTPサーバでメールを送信するためのユーティリティ

機能:
- テキストメールの送信
- STARTTLS による暗号化
'''
import io
import smtplib
from contextlib import redirect_stdout, redirect_stderr
from email.mime.text import MIMEText
from email.utils import formatdate, make_msgid, formataddr


def send(
        smtp_server: str = None,    # SMTPサーバー
        smtp_port: int = None,      # SMTPポート
        smtp_user: str = None,      # SMTPユーザー
        smtp_pwd: str = None,       # SMTPパスワード
        from_address: str = None,   # 実際の送信元（envelope-from, Return-Path）
        from_display: str = None,   # 表示用 From（例: "山田太郎 <yamada@example.com>"）
        return_path: str = None,    # Return-Path
        to_list: list = None,       # 宛先(To)
        cc_list: list = None,       # CC宛先
        bcc_list: list = None,      # BCC宛先
        subject:str = None,         # メールの件名
        body:str = None,            # メール本文
    ):
    '''
    SMTPを使ってメールを送信する関数
    TLS前提

    exsample:
        mail_text, mail_log = smtp.send(
            smtp_server = smtp_server,
            smtp_port = smtp_port,
            smtp_user = smtp_user,
            smtp_pwd = smtp_pwd,
            from_address = from_address,
            to_list = to_list,
            subject = subject,
            body = body,
        )
    '''
    if not all([smtp_server, smtp_port, smtp_user, smtp_pwd, from_address, to_list]):
        msg = '必須項目が設定されていません'
        return msg, None

    # --- 宛先の整理 ---
    cc_list = cc_list or []
    bcc_list = bcc_list or []
    if return_path:
        bcc_list.append(return_path)
    else:
        bcc_list.append(from_address)
    all_recipients = to_list + cc_list + bcc_list

    # --- メール本文の構築 ---
    msg = MIMEText(body, 'plain', 'utf-8')
    msg['Subject'] = subject

    msg['From'] = formataddr((from_display, from_address)) if from_display else from_address
    msg['To'] = ', '.join(to_list)
    if cc_list:
        msg['Cc'] = ', '.join(cc_list)
    msg['Date'] = formatdate(localtime=True)

    # Message-Idを生成
    msgid_option = from_address.split('@')
    msg_id = make_msgid(idstring=msgid_option[0], domain=msgid_option[1])
    msg['Message-Id'] = msg_id

    # Return-Pathを設定
    return_path = return_path if return_path else from_address
    msg['Return-Path'] = return_path

    # 一時的に標準出力を差し替え
    log_buffer = io.StringIO()

    # 送信内容をText化
    mail_text = f'From: {from_address}\nTo: {to_list}\nCc: {cc_list}\nBcc: {bcc_list}\nMessage-Id: {msg_id}\nReturn-Path: {return_path}'
    mail_text = f'{mail_text}\nSubject: {subject}\n---\n{body}'

    # 送信
    try:
        with redirect_stdout(log_buffer), redirect_stderr(log_buffer):
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.set_debuglevel(2)
                server.starttls()
                server.login(smtp_user, smtp_pwd)
                server.sendmail(from_address, all_recipients, msg.as_string())
        mail_log = log_buffer.getvalue()
    except Exception as e:
        mail_log = f'mail send error:\n{str(e)}\n\n{log_buffer.getvalue()}'
    return mail_text, mail_log



if __name__ == '__main__':
    print(__doc__.strip())
