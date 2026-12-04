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

  // Cuidados exibidos abaixo da cena da unha, em "Como podemos cuidar dos seus pés".
  // A experiência da unha encravada fica na cena principal (index.html, #cuidados).
  // acao: 'geral' (leva às unidades) ou 'instagram' (abre o perfil).
  // Para adicionar um serviço confirmado pela proprietária, copie um bloco e ajuste.
  servicos: [
    {
      id: 'avaliacao',
      visual: 'foto',
      titulo: 'Avaliação podológica',
      texto: 'Para quem quer entender o que está incomodando nos pés. Você escolhe a unidade e a equipe confirma o horário pelo WhatsApp.',
      // Foto autorizada do atendimento: coloque o arquivo em assets/img/ e informe o caminho
      // (por exemplo 'assets/img/atendimento.webp'). Vazio = espaço reservado para a foto.
      foto: '',
      alt: 'Atendimento na PodoVip',
      botao: 'Escolher unidade',
      acao: 'geral'
    },
    {
      id: 'orientacoes',
      visual: 'editorial',
      titulo: 'Orientações de cuidados',
      texto: 'Para cuidar dos pés no dia a dia, entre uma consulta e outra. A equipe publica orientações no Instagram.',
      botao: 'Ver conteúdos no Instagram',
      acao: 'instagram'
    }
  ],

  // Orientações gerais do cartão "Orientações de cuidados".
  // Substitua pelos conteúdos publicados no perfil quando a proprietária aprovar.
  orientacoes: [
    'Corte as unhas retas, sem aprofundar os cantos.',
    'Seque bem entre os dedos depois do banho.',
    'Prefira calçados que não apertem os dedos.'
  ]
};
