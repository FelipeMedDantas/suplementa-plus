# Project Overview - Suplementa+

## 1. Visão Geral
O Suplementa+ é um e-commerce simplificado de suplementos alimentares que utiliza Inteligência Artificial para oferecer recomendações personalizadas de produtos com base no perfil físico, objetivo e orçamento do usuário.

## 2. Problema
Consumidores iniciantes ou intermediários frequentemente têm dúvidas sobre quais suplementos comprar, combinam produtos ineficazes para seus objetivos ou extrapolam o orçamento pretendido.

## 3. Solução
Uma plataforma focada em conversão inteligente, onde o banco de dados armazena o catálogo e os perfis, enquanto a IA atua como um nutricionista esportivo virtual sugerindo kits sob medida.

## 4. Estado de implementação

- **Change 07 - Estrutura de Dados e Estado de Autenticação (Login/Xano): implementada em 2026-11-03.** O `AuthState` em `state.py` mantém credenciais e dados básicos do utilizador, persiste o token no `LocalStorage`, oferece login/cadastro/logout e validação opcional da sessão em `/auth/me`. Esta entrega cobre apenas o estado e a integração backend: não inclui telas, guards de rota ou autorização de operações administrativas na interface.