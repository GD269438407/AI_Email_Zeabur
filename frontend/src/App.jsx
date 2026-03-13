import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API = 'http://localhost:8000';

const styles = {
  app: { fontFamily: 'Arial, sans-serif', maxWidth: 1100, margin: '0 auto', padding: 24, background: '#f5f7fb', minHeight: '100vh' },
  header: { background: 'linear-gradient(135deg, #1a73e8, #0d47a1)', color: '#fff', borderRadius: 12, padding: '24px 32px', marginBottom: 24 },
  h1: { margin: 0, fontSize: 28 },
  subtitle: { margin: '8px 0 0', opacity: 0.85, fontSize: 15 },
  card: { background: '#fff', borderRadius: 12, padding: 24, marginBottom: 20, boxShadow: '0 2px 8px rgba(0,0,0,0.08)' },
  row: { display: 'flex', gap: 12, alignItems: 'flex-start', flexWrap: 'wrap' },
  input: { flex: 1, minWidth: 220, padding: '10px 14px', border: '1px solid #dde', borderRadius: 8, fontSize: 15, outline: 'none' },
  textarea: { width: '100%', padding: '10px 14px', border: '1px solid #dde', borderRadius: 8, fontSize: 14, resize: 'vertical', boxSizing: 'border-box', outline: 'none' },
  btn: { padding: '10px 22px', borderRadius: 8, border: 'none', cursor: 'pointer', fontSize: 15, fontWeight: 600 },
  btnPrimary: { background: '#1a73e8', color: '#fff' },
  btnSuccess: { background: '#34a853', color: '#fff' },
  btnDanger: { background: '#ea4335', color: '#fff', padding: '6px 14px', fontSize: 13 },
  btnCopy: { background: '#f1f3f4', color: '#333', padding: '6px 14px', fontSize: 13 },
  table: { width: '100%', borderCollapse: 'collapse', fontSize: 14 },
  th: { background: '#f1f3f4', padding: '10px 12px', textAlign: 'left', borderBottom: '1px solid #e0e0e0' },
  td: { padding: '10px 12px', borderBottom: '1px solid #f0f0f0', verticalAlign: 'top' },
  tag: { display: 'inline-block', padding: '2px 10px', borderRadius: 20, fontSize: 12, fontWeight: 600 },
  tagNew: { background: '#e8f0fe', color: '#1a73e8' },
  tagContacted: { background: '#fef9e7', color: '#f39c12' },
  tagReplied: { background: '#eafaf1', color: '#27ae60' },
  modal: { position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000 },
  modalBox: { background: '#fff', borderRadius: 12, padding: 28, maxWidth: 640, width: '90%', maxHeight: '80vh', overflowY: 'auto' },
  alert: { padding: '10px 16px', borderRadius: 8, marginBottom: 12, fontSize: 14 },
  alertErr: { background: '#fdecea', color: '#c62828' },
  alertOk: { background: '#e8f5e9', color: '#2e7d32' },
  label: { display: 'block', marginBottom: 6, fontWeight: 600, fontSize: 14, color: '#333' },
  sectionTitle: { fontSize: 18, fontWeight: 700, margin: '0 0 16px', color: '#1a1a2e' },
  spin: { display: 'inline-block', animation: 'spin 1s linear infinite' },
};

const statusColor = (s) => {
  if (s === 'new') return styles.tagNew;
  if (s === 'contacted') return styles.tagContacted;
  if (s === 'replied') return styles.tagReplied;
  return { background: '#eee', color: '#555' };
};

export default function App() {
  // ── 状态 ──────────────────────────────────────────────────
  const [tab, setTab] = useState('search');
  const [keyword, setKeyword] = useState('');
  const [productDesc, setProductDesc] = useState('');
  const [senderName, setSenderName] = useState('');
  const [senderCompany, setSenderCompany] = useState('');
  const [buyers, setBuyers] = useState([]);
  const [leads, setLeads] = useState([]);
  const [loading, setLoading] = useState(false);
  const [msg, setMsg] = useState(null);
  const [emailModal, setEmailModal] = useState(null); // {subject, body, company}
  const [pipelineRunning, setPipelineRunning] = useState(false);

  useEffect(() => { loadLeads(); }, []);

  const showMsg = (text, type = 'ok') => {
    setMsg({ text, type });
    setTimeout(() => setMsg(null), 4000);
  };

  // ── 搜索买家 ──────────────────────────────────────────────
  const handleSearch = async () => {
    if (!keyword.trim()) return showMsg('请输入产品关键词', 'err');
    setLoading(true);
    setBuyers([]);
    try {
      const r = await axios.post(`${API}/search_buyers`, { keyword, num_results: 10 });
      setBuyers(r.data.buyers);
      showMsg(`找到 ${r.data.count} 个潜在买家`);
    } catch (e) {
      showMsg('搜索失败: ' + (e.response?.data?.detail || e.message), 'err');
    }
    setLoading(false);
  };

  // ── 为单个买家生成邮件 ─────────────────────────────────────
  const handleGenerateEmail = async (buyer) => {
    if (!productDesc.trim()) return showMsg('请先填写产品描述', 'err');
    setLoading(true);
    try {
      // 1. 抓取公司信息
      const scraped = await axios.post(`${API}/extract_company`, { website_url: buyer.website });
      const companyDesc = scraped.data.company_info?.company_description || buyer.snippet || '';

      // 2. 生成邮件
      const gen = await axios.post(`${API}/generate_email`, {
        product_description: productDesc,
        company_description: companyDesc,
        company_name: buyer.company_name,
        sender_name: senderName || 'Sales Team',
        sender_company: senderCompany || 'Our Company',
      });

      // 3. 查找邮箱
      const emailRes = await axios.post(`${API}/find_email`, { website_url: buyer.website });
      const foundEmail = emailRes.data.emails?.[0]?.email || '';

      setEmailModal({
        subject: gen.data.email.subject,
        body: gen.data.email.email_body,
        company: buyer.company_name,
        website: buyer.website,
        industry: scraped.data.company_info?.industry || '',
        foundEmail,
      });
    } catch (e) {
      showMsg('生成失败: ' + (e.response?.data?.detail || e.message), 'err');
    }
    setLoading(false);
  };

  // ── 保存线索 ──────────────────────────────────────────────
  const handleSaveLead = async () => {
    if (!emailModal) return;
    try {
      await axios.post(`${API}/save_lead`, {
        company_name: emailModal.company,
        website: emailModal.website,
        industry: emailModal.industry,
        email: emailModal.foundEmail,
        email_subject: emailModal.subject,
        email_body: emailModal.body,
      });
      showMsg('线索已保存！');
      setEmailModal(null);
      loadLeads();
    } catch (e) {
      showMsg('保存失败', 'err');
    }
  };

  // ── 读取线索 ──────────────────────────────────────────────
  const loadLeads = async () => {
    try {
      const r = await axios.get(`${API}/leads`);
      setLeads(r.data.leads);
    } catch (e) { /* silent */ }
  };

  // ── 更新线索状态 ───────────────────────────────────────────
  const handleStatusChange = async (id, status) => {
    await axios.put(`${API}/leads/${id}/status`, { status });
    loadLeads();
  };

  // ── 删除线索 ──────────────────────────────────────────────
  const handleDeleteLead = async (id) => {
    if (!window.confirm('确定删除这条线索？')) return;
    await axios.delete(`${API}/leads/${id}`);
    showMsg('线索已删除');
    loadLeads();
  };

  // ── 复制文本 ──────────────────────────────────────────────
  const copyText = (text) => {
    navigator.clipboard.writeText(text).then(() => showMsg('已复制到剪贴板'));
  };

  // ── 全自动流程 ─────────────────────────────────────────────
  const handleAutoPipeline = async () => {
    if (!keyword.trim() || !productDesc.trim()) {
      return showMsg('请填写产品关键词和产品描述', 'err');
    }
    setPipelineRunning(true);
    showMsg('🤖 全自动流程启动中…');
    try {
      const searchRes = await axios.post(`${API}/search_buyers`, { keyword, num_results: 5 });
      const buyerList = searchRes.data.buyers;

      for (const buyer of buyerList) {
        try {
          const scraped = await axios.post(`${API}/extract_company`, { website_url: buyer.website });
          const companyDesc = scraped.data.company_info?.company_description || '';
          const gen = await axios.post(`${API}/generate_email`, {
            product_description: productDesc,
            company_description: companyDesc,
            company_name: buyer.company_name,
            sender_name: senderName || 'Sales Team',
            sender_company: senderCompany || 'Our Company',
          });
          const emailRes = await axios.post(`${API}/find_email`, { website_url: buyer.website });
          const foundEmail = emailRes.data.emails?.[0]?.email || '';
          await axios.post(`${API}/save_lead`, {
            company_name: buyer.company_name,
            website: buyer.website,
            industry: scraped.data.company_info?.industry || '',
            email: foundEmail,
            email_subject: gen.data.email.subject,
            email_body: gen.data.email.email_body,
          });
        } catch (e) { /* continue */ }
      }

      showMsg(`✅ 全自动流程完成！已处理 ${buyerList.length} 个买家`);
      loadLeads();
      setTab('leads');
    } catch (e) {
      showMsg('流程失败: ' + e.message, 'err');
    }
    setPipelineRunning(false);
  };

  // ── 渲染 ──────────────────────────────────────────────────
  return (
    <div style={styles.app}>
      <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>

      {/* 顶部标题 */}
      <div style={styles.header}>
        <h1 style={styles.h1}>🌏 AI Export Hunter</h1>
        <p style={styles.subtitle}>AI 驱动的外贸开发工具 — 自动找买家、生成开发信</p>
      </div>

      {/* 全局提示 */}
      {msg && (
        <div style={{ ...styles.alert, ...(msg.type === 'err' ? styles.alertErr : styles.alertOk) }}>
          {msg.text}
        </div>
      )}

      {/* Tab 切换 */}
      <div style={{ display: 'flex', gap: 8, marginBottom: 20 }}>
        {[['search', '🔍 搜索买家'], ['leads', `📋 线索管理 (${leads.length})`]].map(([key, label]) => (
          <button key={key} onClick={() => setTab(key)} style={{
            ...styles.btn,
            background: tab === key ? '#1a73e8' : '#fff',
            color: tab === key ? '#fff' : '#333',
            border: '1px solid #dde',
          }}>{label}</button>
        ))}
      </div>

      {/* ── 搜索买家 Tab ── */}
      {tab === 'search' && (
        <>
          {/* 产品信息 */}
          <div style={styles.card}>
            <p style={styles.sectionTitle}>📦 你的产品信息</p>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginBottom: 12 }}>
              <div>
                <label style={styles.label}>发件人姓名</label>
                <input style={styles.input} value={senderName} onChange={e => setSenderName(e.target.value)} placeholder="e.g. Michael Zhang" />
              </div>
              <div>
                <label style={styles.label}>公司名称</label>
                <input style={styles.input} value={senderCompany} onChange={e => setSenderCompany(e.target.value)} placeholder="e.g. SunPower Manufacturing" />
              </div>
            </div>
            <label style={styles.label}>产品描述（用于生成邮件）</label>
            <textarea rows={3} style={styles.textarea} value={productDesc}
              onChange={e => setProductDesc(e.target.value)}
              placeholder="e.g. High-efficiency monocrystalline solar panels, 400W-600W, CE certified, competitive factory price, MOQ 50 units" />
          </div>

          {/* 搜索 */}
          <div style={styles.card}>
            <p style={styles.sectionTitle}>🔍 搜索海外买家</p>
            <div style={styles.row}>
              <input style={styles.input} value={keyword} onChange={e => setKeyword(e.target.value)}
                placeholder="产品关键词，如: solar panel importer USA"
                onKeyDown={e => e.key === 'Enter' && handleSearch()} />
              <button style={{ ...styles.btn, ...styles.btnPrimary }} onClick={handleSearch} disabled={loading}>
                {loading ? '搜索中…' : '🔍 搜索'}
              </button>
              <button style={{ ...styles.btn, ...styles.btnSuccess }} onClick={handleAutoPipeline}
                disabled={pipelineRunning || loading}>
                {pipelineRunning ? '⏳ 运行中…' : '🤖 全自动开发'}
              </button>
            </div>
          </div>

          {/* 搜索结果 */}
          {buyers.length > 0 && (
            <div style={styles.card}>
              <p style={styles.sectionTitle}>找到 {buyers.length} 个潜在买家</p>
              <table style={styles.table}>
                <thead>
                  <tr>
                    <th style={styles.th}>公司</th>
                    <th style={styles.th}>网站</th>
                    <th style={styles.th}>描述</th>
                    <th style={styles.th}>操作</th>
                  </tr>
                </thead>
                <tbody>
                  {buyers.map((b, i) => (
                    <tr key={i}>
                      <td style={styles.td}><b>{b.company_name}</b></td>
                      <td style={styles.td}>
                        <a href={b.website} target="_blank" rel="noreferrer" style={{ color: '#1a73e8' }}>
                          {b.website.replace('https://', '').split('/')[0]}
                        </a>
                      </td>
                      <td style={{ ...styles.td, maxWidth: 280, fontSize: 13, color: '#555' }}>{b.snippet || b.title}</td>
                      <td style={styles.td}>
                        <button style={{ ...styles.btn, ...styles.btnPrimary, padding: '6px 14px', fontSize: 13 }}
                          onClick={() => handleGenerateEmail(b)} disabled={loading}>
                          ✍️ 生成邮件
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}

      {/* ── 线索管理 Tab ── */}
      {tab === 'leads' && (
        <div style={styles.card}>
          <div style={{ ...styles.row, justifyContent: 'space-between', marginBottom: 16 }}>
            <p style={{ ...styles.sectionTitle, margin: 0 }}>📋 客户线索管理</p>
            <button style={{ ...styles.btn, ...styles.btnPrimary }} onClick={loadLeads}>🔄 刷新</button>
          </div>
          {leads.length === 0 ? (
            <p style={{ color: '#888', textAlign: 'center', padding: 40 }}>暂无线索，去搜索买家添加吧！</p>
          ) : (
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>公司</th>
                  <th style={styles.th}>邮箱</th>
                  <th style={styles.th}>邮件主题</th>
                  <th style={styles.th}>状态</th>
                  <th style={styles.th}>操作</th>
                </tr>
              </thead>
              <tbody>
                {leads.map(lead => (
                  <tr key={lead.id}>
                    <td style={styles.td}>
                      <b>{lead.company_name}</b>
                      <div style={{ fontSize: 12, color: '#888' }}>{lead.industry}</div>
                    </td>
                    <td style={{ ...styles.td, fontSize: 13 }}>{lead.email || '—'}</td>
                    <td style={{ ...styles.td, maxWidth: 200, fontSize: 13 }}>
                      {lead.email_subject}
                    </td>
                    <td style={styles.td}>
                      <span style={{ ...styles.tag, ...statusColor(lead.status) }}>{lead.status}</span>
                    </td>
                    <td style={{ ...styles.td }}>
                      <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                        <button style={{ ...styles.btn, ...styles.btnCopy }}
                          onClick={() => setEmailModal({ ...lead, subject: lead.email_subject, body: lead.email_body, company: lead.company_name, foundEmail: lead.email, readOnly: true })}>
                          👁 查看
                        </button>
                        <select style={{ padding: '4px 8px', borderRadius: 6, border: '1px solid #dde', fontSize: 13 }}
                          value={lead.status} onChange={e => handleStatusChange(lead.id, e.target.value)}>
                          <option value="new">new</option>
                          <option value="contacted">contacted</option>
                          <option value="replied">replied</option>
                          <option value="closed">closed</option>
                        </select>
                        <button style={{ ...styles.btn, ...styles.btnDanger }}
                          onClick={() => handleDeleteLead(lead.id)}>🗑</button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      {/* ── 邮件弹窗 ── */}
      {emailModal && (
        <div style={styles.modal} onClick={e => e.target === e.currentTarget && setEmailModal(null)}>
          <div style={styles.modalBox}>
            <h3 style={{ marginTop: 0 }}>📧 {emailModal.company} — 开发信</h3>
            {emailModal.foundEmail && (
              <p style={{ fontSize: 13, color: '#555' }}>
                📮 找到邮箱: <b>{emailModal.foundEmail}</b>
              </p>
            )}
            <label style={styles.label}>主题</label>
            <input style={{ ...styles.input, width: '100%', boxSizing: 'border-box', marginBottom: 12 }}
              value={emailModal.subject} readOnly />
            <label style={styles.label}>正文</label>
            <textarea rows={12} style={styles.textarea} value={emailModal.body} readOnly />
            <div style={{ ...styles.row, marginTop: 16, justifyContent: 'flex-end' }}>
              <button style={{ ...styles.btn, ...styles.btnCopy }}
                onClick={() => copyText(`Subject: ${emailModal.subject}\n\n${emailModal.body}`)}>
                📋 复制全文
              </button>
              {!emailModal.readOnly && (
                <button style={{ ...styles.btn, ...styles.btnSuccess }} onClick={handleSaveLead}>
                  💾 保存线索
                </button>
              )}
              <button style={{ ...styles.btn, background: '#eee' }} onClick={() => setEmailModal(null)}>关闭</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
