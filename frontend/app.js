const API_BASE = "http://localhost:8000";

const statusEl = document.querySelector("#status");
const tbody = document.querySelector("#produtos-body");
const reloadBtn = document.querySelector("#reload");
const metricTotal = document.querySelector("#metric-total");
const metricEstoque = document.querySelector("#metric-estoque");
const metricValor = document.querySelector("#metric-valor");
const detalhesContainer = document.querySelector("#detalhes-conteudo");
const form = document.querySelector("#produto-form");
const logList = document.querySelector("#log-list");

const state = {
  produtos: [],
  selecionado: null,
  logs: [],
};

async function carregarProdutos(silencioso = false) {
  if (!silencioso) {
    setStatus("Carregando produtos...");
  }
  toggleReload(false);
  try {
    const resposta = await fetch(`${API_BASE}/produtos`);
    if (!resposta.ok) {
      const payload = await safeJson(resposta);
      throw new Error(payload?.detail || `Erro ao buscar produtos (${resposta.status})`);
    }
    const produtos = await resposta.json();
    state.produtos = produtos;
    listarProdutos(produtos);
    renderMetrics(produtos);
    if (state.selecionado) {
      selecionarProduto(state.selecionado.id);
    }
    setStatus(`${produtos.length} produto(s) sincronizado(s) com sucesso.`);
    registrarLog("Lista de produtos atualizada.");
  } catch (error) {
    console.error(error);
    setStatus(error.message || "Erro inesperado ao carregar produtos.");
    registrarLog(`Erro de listagem: ${error.message}`);
  } finally {
    toggleReload(true);
  }
}

function listarProdutos(produtos) {
  tbody.innerHTML = "";
  if (!produtos.length) {
    tbody.innerHTML = '<tr><td colspan="5">Nenhum produto cadastrado.</td></tr>';
    detalhesContainer.innerHTML = "<p>Cadastre um produto para começar.</p>";
    return;
  }

  const fragment = document.createDocumentFragment();
  produtos.forEach((produto) => {
    const linha = document.createElement("tr");
    linha.innerHTML = `
      <td>${produto.titulo}</td>
      <td>${produto.categoria}</td>
      <td>${formatCurrency(produto.preco)}</td>
      <td>${produto.estoque}</td>
      <td>${produto.produtor}</td>
    `;
    linha.addEventListener("click", () => selecionarProduto(produto.id));
    fragment.appendChild(linha);
  });
  tbody.appendChild(fragment);
}

function renderMetrics(produtos) {
  const total = produtos.length;
  const estoque = produtos.reduce((acc, item) => acc + Number(item.estoque || 0), 0);
  const valor = produtos.reduce(
    (acc, item) => acc + Number(item.preco || 0) * Number(item.estoque || 0),
    0
  );

  metricTotal.textContent = total.toString();
  metricEstoque.textContent = estoque.toString();
  metricValor.textContent = formatCurrency(valor);
}

function selecionarProduto(id) {
  const produto = state.produtos.find((item) => item.id === id);
  state.selecionado = produto || null;
  if (!produto) {
    detalhesContainer.innerHTML = "<p>Registro não encontrado. Tente sincronizar novamente.</p>";
    return;
  }

  detalhesContainer.innerHTML = `
    <h3>${produto.titulo}</h3>
    <p>${produto.descricao}</p>
    <dl>
      <dt>Categoria</dt>
      <dd>${produto.categoria}</dd>
      <dt>Preço</dt>
      <dd>${formatCurrency(produto.preco)}</dd>
      <dt>Estoque</dt>
      <dd>${produto.estoque} ${produto.unidade_medida}</dd>
      <dt>Produtor</dt>
      <dd>${produto.produtor}</dd>
      <dt>ID Airtable</dt>
      <dd>${produto.id}</dd>
    </dl>
  `;
}

function setStatus(texto) {
  statusEl.textContent = texto;
}

function toggleReload(habilitar) {
  reloadBtn.disabled = !habilitar;
}

function formatCurrency(valor) {
  return Number(valor || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

async function safeJson(response) {
  try {
    return await response.json();
  } catch {
    return null;
  }
}

function registrarLog(message) {
  const timestamp = new Date().toLocaleTimeString("pt-BR", { hour12: false });
  state.logs.unshift(`[${timestamp}] ${message}`);
  state.logs = state.logs.slice(0, 8);
  logList.innerHTML = state.logs.map((log) => `<li>${log}</li>`).join("");
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(form);
  const payload = {
    titulo: formData.get("titulo").trim(),
    descricao: formData.get("descricao").trim(),
    categoria: formData.get("categoria"),
    preco: Number(formData.get("preco")),
    unidade_medida: formData.get("unidade_medida").trim(),
    estoque: Number(formData.get("estoque")),
    produtor: formData.get("produtor").trim(),
  };

  setStatus("Validando e enviando produto...");
  const submitButton = form.querySelector("button[type='submit']");
  submitButton.disabled = true;
  try {
    const resposta = await fetch(`${API_BASE}/produtos`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!resposta.ok) {
      const erro = await safeJson(resposta);
      throw new Error(erro?.detail || "Falha ao salvar no Airtable");
    }
    const produto = await resposta.json();
    registrarLog(`Produto ${produto.titulo} criado.`);
    setStatus("Produto cadastrado com sucesso!");
    form.reset();
    form.categoria.value = "Fruta";
    await carregarProdutos(true);
    selecionarProduto(produto.id);
  } catch (error) {
    console.error(error);
    setStatus(error.message || "Erro ao salvar produto.");
    registrarLog(`Erro no cadastro: ${error.message}`);
  } finally {
    submitButton.disabled = false;
  }
});

reloadBtn.addEventListener("click", () => carregarProdutos());
window.addEventListener("DOMContentLoaded", () => carregarProdutos());
