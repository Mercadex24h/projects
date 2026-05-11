import os
import requests
from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()
app = FastAPI()

def buscar_campo_por_codigo(entidade, codigo):
    campos = entidade.get('custom_fields_values') or []

    for campo in campos:
        if campo.get('field_code') == codigo:
            valores = campo.get('values') or []

            if valores:
                return valores[0].get('value')
            
    return None

def buscar_campo_por_id(entidade, codigo):
      campos = entidade.get('custom_fields_values') or []

      for campo in campos:
            if campo.get('field_id') == codigo:
                  valores = campo.get('values') or []
                  if valores:
                        return valores[0].get('value')
                  
      return None

def criar_nota_no_lead(lead_id, texto):
      kommo_subdomain = os.getenv ('KOMMO_SUBDOMAIN')
      kommo_token = os.getenv('KOMMO_TOKEN')

      url = f'https://{kommo_subdomain}.kommo.com/api/v4/leads/notes'

      headers = {
            'Authorization': f'Bearer {kommo_token}',
            'Content-Type':'application/json',
            'Accept':'application/json'
      }
      payload = [
            {
                  'entity_id':lead_id,
                  'note_type':'common',
                  'params':{
                        'text':texto
                  }
            }
      ]
      response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=15
      )

      try:
            resposta = response.json()
      except Exception:
            resposta = response.text
      return{
           'status_code':response.status_code,
           'ok': response.ok,
           'resposta': resposta
     }

@app.get('/')
def home():
    return{
        'mensagem':'API Kommo + Asaas rodando'

    }

@app.get('/health')
def health():
    return {
        'ok': True
    }

@app.get('/config-check')
def config_check():
    return {
        'kommo_subdomain': os.getenv('KOMMO_SUBDOMAIN'),
        'kommo_token_configurado': bool(os.getenv('KOMMO_TOKEN')),
        'asaas_token_configurado': bool(os.getenv('ASAAS_TOKEN')),
        'asaas_base_url': os.getenv('ASAAS_BASE_URL')
    }

@app.get('/kommo/teste')
def kommo_teste():
    kommo_subdomain = os.getenv('KOMMO_SUBDOMAIN')
    kommo_token = os.getenv('KOMMO_TOKEN')

    url = f'https://{kommo_subdomain}.kommo.com/api/v4/account'

    headers = {
    'Authorization': f'Bearer {kommo_token}',
    'Content-Type': 'application/json',
    'Accept': 'application/json'
}

    response = requests.get(url, headers=headers, timeout=15)

    try:
        resposta = response.json()

    except Exception:
        resposta = response.text
    
    return{
        'status_code': response.status_code,
        'ok':response.ok,
        'resposta': resposta
    }

@app.get('/kommo/lead/{lead_id}')
def buscar_lead(lead_id: int):
    kommo_subdomain = os.getenv ('KOMMO_SUBDOMAIN')
    kommo_token = os.getenv ('KOMMO_TOKEN')

    url = f'https://{kommo_subdomain}.kommo.com/api/v4/leads/{lead_id}'

    headers = {
        'Authorization': f'Bearer {kommo_token}',
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }

    response = requests.get(
        url,
        headers=headers,
        params={
            'with':'contacts'
        },
        timeout=15
    )

    try:
        resposta = response.json()
    except Exception:
        resposta = response.text

    return{
        'status_code':response.status_code,
        'ok':response.ok,
        'url_chamada':url,
        'resposta':resposta
        }

@app.get('/kommo/contact/{contact_id}')
def buscar_contato(contact_id: int):
    kommo_subdomain = os.getenv('KOMMO_SUBDOMAIN')
    kommo_token = os.getenv('KOMMO_TOKEN')

    url = f'https://{kommo_subdomain}.kommo.com/api/v4/contacts/{contact_id}'

    headers = {
        'Authorization':f'Bearer {kommo_token}',
        'Content-Type': 'application/json',
        'Accept': 'application/json' 
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=15
    )

    try:
        resposta = response.json()
    except Exception:
        resposta = response.text

    return {
            'status_code':response.status_code,
            'ok': response.ok,
            'url_chamada': url,
            'resposta':resposta
        }

@app.get('/kommo/contact/dados/{contact_id}')
def dados_contato(contact_id: int):
    kommo_subdomain = os.getenv('KOMMO_SUBDOMAIN')
    kommo_token = os.getenv('KOMMO_TOKEN')

    url = f'https://{kommo_subdomain}.kommo.com/api/v4/contacts/{contact_id}'

    headers = {
        'Authorization': f'Bearer {kommo_token}',
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }

    response = requests.get(url, headers=headers, timeout=15)

    try:
        contato = response.json()
    except Exception:
        return{
            'ok': False,
            'erro': response.text
        }
    
    email = buscar_campo_por_codigo (contato, 'EMAIL')
    telefone = buscar_campo_por_codigo (contato, 'PHONE')

    return {
        'status_code': response.status_code,
        'ok': response.ok,
        'contact_id': contact_id,
        'nome': contato.get('name'),
        'email': email,
        'telefone': telefone,
        'resposta_original': contato 
    }

@app.get('/kommo/lead/dados-boleto/{lead_id}')
def dados_boleto(lead_id: int):
        kommo_subdomain = os.getenv('KOMMO_SUBDOMAIN')
        kommo_token = os.getenv('KOMMO_TOKEN')

        headers = {
            'Authorization': f'Bearer {kommo_token}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }

        lead_url = f'https://{kommo_subdomain}.kommo.com/api/v4/leads/{lead_id}'

        lead_response = requests.get(
            lead_url,
            headers=headers,
            params={
                'with': 'contacts'
            },
            timeout=15
        )
        
        try:
            lead = lead_response.json()
        except Exception:
            return {
                'ok': False,
                'erro': 'Erro ao buscar lead no Kommo.',
                'resposta': lead
            }
        
        contatos = lead.get('_embedded', {}).get('contacts', [])

        contact_id = None 

        for contato_resumo in contatos:
            if contato_resumo.get('is_main'):
                contact_id = contato_resumo.get('id')
                break

        if not contact_id and contatos:
                contact_id = contatos[0].get('id')

        contato = None
        nome = None
        email = None
        telefone = None

        if contact_id:
            contact_url = f'https://{kommo_subdomain}.kommo.com/api/v4/contacts/{contact_id}'

            contact_response = requests.get(
                contact_url,
                headers=headers,
                timeout=15
            )

            try:
                contato = contact_response.json()
            except Exception:
                return{
                    'ok': False,
                    'erro': 'Nãio foi possível ler a resposta do Kommo ao buscar o contato.',
                    'resposta': contact_response.text
                }
        
        if contact_response.ok:
            nome = contato.get('name')
            email = buscar_campo_por_codigo(contato, 'EMAIL')
            telefone = buscar_campo_por_codigo(contato, 'PHONE')

        valor = float (lead.get('price') or 0)

        cpf_cnpj = buscar_campo_por_id(contato, 1304754)

        problemas = []
    
        if not contact_id:
            problemas.append('O lead não possui contato vinculado.')
        
        if not nome:
            problemas.append('Nome do contato não preenchido.')
            
        if not email:
                problemas.append('E-mail do contato não preenchido')
                
        if not telefone:
                    problemas.append('Telefone do contato não preenchido.')
                    
        if not cpf_cnpj:
                        problemas.append('CPF/CNPJ não preenchido.')
                        
        if not valor or valor <= 0:
                            problemas.append('Valor da venda está vazio ou zerado.')
                            

        pode_gerar_boleto = len(problemas) == 0



        return {
        'ok': True,
        'lead_id': lead_id,
        'contact_id': contact_id,
        'nome': nome,
        'email': email,
        'telefone': telefone,
        'cpf_cnpj': cpf_cnpj,
        'valor': valor,
        'pipeline_id': lead.get('pipeline_id'),
        'status_id': lead.get('status_id'),
        'pode_gerar_boleto': pode_gerar_boleto,
        'problemas': problemas
    }
@app.get('/kommo/campos/contatos')
def listar_campos_contatos():
     kommo_subdomain = os.getenv('KOMMO_SUBDOMAIN')
     kommo_token = os.getenv('KOMMO_TOKEN')

     url = f'https://{kommo_subdomain}.kommo.com/api/v4/contacts/custom_fields'

     headers = {
          'Authorization': f'Bearer {kommo_token}',
          'Content-Type':'application/json',
          'Accept':'application/json'
     }
     response = requests.get(
          url,
          headers=headers,
          timeout=15
     )
     try:
                resposta = response.json()
     except Exception:
                resposta = response.text

    
     return {
    'status_code': response.status_code,
    'ok': response.ok,
    'url_chamada':url,
    'resposta': resposta
          }
@app.post('/kommo/lead/nota-teste/{lead_id}')
def nota_teste(lead_id: int):
      texto = 'Teste de nota criada pela integração Python + Kommo.'

      resultado = criar_nota_no_lead(lead_id, texto)

      return resultado
     
@app.post('/kommo/lead/validar-boleto/{lead_id}')
def validar_boleto_e_criar_nota(lead_id: int):
      dados = dados_boleto(lead_id)

      if not dados.get('ok'):
            return dados
      if dados.get('pode_gerar_boleto'):
            return{
                  'ok':True,
                  'lead_id':lead_id,
                  'pode_gerar_boleto':True,
                  'nota_criada': False,
                  'mensagem':'Lead possui os dados necessários para gerar o boleto.'
            }
      problemas = dados.get('problemas') or []

      texto = (
            '⚠️ Boleto não gerado.\n\n'
            'Revise as seguintes informações antes de tentar novamente:\n'
            +'\n'.join([f'-{problema}' for problema in problemas])
      )
      resultado_nota = criar_nota_no_lead(lead_id, texto)

      return {
            'ok':True,
            'lead_id': lead_id,
            'pode_gerar_boleto': False,
            'nota_criada':resultado_nota.get('ok'),
            'problemas': problemas,
            'resultado_nota': resultado_nota
      }