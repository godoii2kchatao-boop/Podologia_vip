/*
 * PodoVip — dados da clínica em um único lugar.
 * Depois da reunião, altere apenas este arquivo: logo, telefones, endereços,
 * serviços e textos das mensagens do WhatsApp.
 */
window.PODOVIP = {
  marca: {
    nome: 'PodoVip',
    // Para usar o logo oficial, coloque o arquivo em assets/img/ e informe o caminho,
    // por exemplo: 'assets/img/logo-podovip.svg'. Vazio = logo escrito em texto.
    logo: '',
    instagram: 'https://www.instagram.com/podo_vip/',
    instagramUsuario: '@podo_vip',
    // WhatsApp informado na bio do Instagram (usado quando a unidade não tiver um próprio).
    whatsappPadrao: '5511965855836'
  },

  // Unidades: cada uma pode ter o próprio WhatsApp (somente números, com 55 + DDD).
  unidades: [
    {
      id: 'campinas',
      cidade: 'Campinas',
      endereco: 'Av. Washington Luiz, 3350, Sala 6',
      cidadeUf: 'Campinas - SP',
      whatsapp: '5511965855836'
    },
    {
      id: 'barueri',
      cidade: 'Barueri',
      endereco: 'Estrada dos Romeiros, 448, Sala 10',
      cidadeUf: 'Barueri - SP',
      whatsapp: '5511965855836'
    }
  ],

  // Mensagens que abrem prontas no WhatsApp. {unidade} vira o nome da cidade.
  mensagens: {
    geral: 'Olá! Vi o site da PodoVip e gostaria de agendar uma avaliação na unidade de {unidade}. Quais horários estão disponíveis?',
    unha: 'Olá! Vi o site da PodoVip e gostaria de agendar uma avaliação para unha encravada na unidade de {unidade}. Quais horários estão disponíveis?'
  },

  // Serviços da seção "Como podemos cuidar dos seus pés".
  // acao: 'unha' (agenda com assunto unha encravada), 'geral' (avaliação),
  //       'orientacoes' (abre a lista de orientações) ou 'instagram'.
  // Para adicionar um serviço confirmado pela proprietária, copie um bloco e ajuste.
  servicos: [
    {
      id: 'unha-encravada',
      destaque: true,
      titulo: 'Cuidados com unha encravada',
      texto: 'A unha encravada é um dos temas do Instagram da PodoVip. Se a unha está incomodando, comece por uma avaliação com a equipe.',
      imagem: 'assets/img/unha-macro-card',
      alt: 'Modelo 3D do dedão do pé em close, com a unha em destaque',
      botao: 'Agendar avaliação',
      acao: 'unha'
    },
    {
      id: 'avaliacao',
      titulo: 'Avaliação podológica',
      texto: 'Uma conversa sobre o que você sente e um olhar atento aos seus pés. O horário é combinado com a equipe pelo WhatsApp.',
      imagem: 'assets/img/pe-lateral',
      alt: 'Modelo 3D do pé visto de lado, mostrando o arco',
      botao: 'Escolher unidade',
      acao: 'geral'
    },
    {
      id: 'orientacoes',
      titulo: 'Orientações de cuidados',
      texto: 'Dicas do dia a dia para manter os pés bem cuidados entre uma consulta e outra.',
      imagem: 'assets/img/pe-frente',
      alt: 'Modelo 3D dos dedos do pé vistos de frente',
      botao: 'Ver orientações',
      acao: 'orientacoes'
    }
  ],

  // Orientações gerais exibidas no cartão "Orientações de cuidados".
  // Substitua pelos conteúdos publicados no perfil quando a proprietária aprovar.
  orientacoes: [
    'Corte as unhas retas, sem aprofundar os cantos.',
    'Seque bem entre os dedos depois do banho.',
    'Prefira calçados que não apertem os dedos.'
  ]
};
