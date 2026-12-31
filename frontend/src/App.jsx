import { useState } from 'react';

import './index.css';


function getThreadId() {

  const existingId = localStorage.getItem('ledgerai.thread');

  if (existingId) {
    return existingId;
  }

  const newId = crypto.randomUUID();

  localStorage.setItem('ledgerai.thread', newId);

  return newId;
}


function historyToMessages(history) {

  return history.flatMap(turn => [

    {
      role: 'user',
      text: turn.question
    },

    {
      role: 'assistant',
      text: turn.response.message,
      intent: turn.response.intent,
      status: turn.response.status,
      tables: turn.response.tables,
      joins: turn.response.joins,
      plan: turn.response.sql_plan,
      sql: turn.response.sql,
      attempts: turn.response.sql_attempts,
      validationError: turn.response.validation_error,
      approvalId: turn.response.approval_id,
      turnId: turn.response.turn_id,
      result: turn.response.result,

      resolvedQuestion:
        turn.resolved_question !== turn.question
          ? turn.resolved_question
          : null
    }

  ]);
}


export default function App() {

  const [token, setToken] = useState('');
  const [question, setQuestion] = useState('');
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  // Phase 2E: Short-term memory
  const [threadId, setThreadId] = useState(getThreadId);

  // Phase 2E: Long-term memory
  const [preference, setPreference] = useState('');

  const [notice, setNotice] = useState('');
  const [conversations, setConversations] = useState([]);
  const pending = messages.at(-1)?.status === 'awaiting_approval';


  async function apiRequest(path, method = 'GET', body) {

    const response = await fetch(path, {

      method,

      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token.trim()}`
      },

      ...(body !== undefined && {
        body: JSON.stringify(body)
      })

    });

    const data = await response.json();

    if (!response.ok) {

      throw new Error(
        typeof data.detail === 'string'
          ? data.detail
          : 'Request failed.'
      );

    }

    return data;
  }


  async function sendQuestion(e) {

    e.preventDefault();

    if (!question.trim() || !token.trim() || loading) {
      return;
    }

    const currentQuestion = question.trim();

    setQuestion('');
    setNotice('');
    setLoading(true);

    setMessages(previous => [

      ...previous,

      {
        role: 'user',
        text: currentQuestion
      }

    ]);

    try {

      const data = await apiRequest(

        '/api/chat',

        'POST',

        {
          question: currentQuestion,
          thread_id: threadId,
          turn_id: crypto.randomUUID()
        }

      );

      // Backend checkpoint history is the source of truth.

      if (!Array.isArray(data.history)) {
        throw new Error('Backend did not return conversation history.');
      }

      setMessages(
        historyToMessages(data.history)
      );

    } catch (error) {

      setMessages(previous => [

        ...previous,

        {
          role: 'assistant',
          text: error.message,
          status: 'error'
        }

      ]);

    } finally {

      setLoading(false);

    }
  }


  async function loadHistory(selectedId = threadId) {

    if (!token.trim() || loading) {
      return;
    }

    setLoading(true);
    setNotice('');

    try {

      const [historyData, memoryData, conversationData] = await Promise.all([

        apiRequest(`/api/history/${selectedId}`),

        apiRequest('/api/memory'),
        apiRequest('/api/conversations')

      ]);

      setMessages(
        historyToMessages(historyData.history || [])
      );

      setPreference(memoryData.revenue_basis);
      setConversations(conversationData.conversations || []);
      setThreadId(selectedId);
      localStorage.setItem("ledgerai.thread", selectedId);

      setNotice('Conversation and preferences loaded.');

    } catch (error) {

      setNotice(error.message);

    } finally {

      setLoading(false);

    }
  }


  async function decide(message, approved) {
    if (loading) return;
    setLoading(true);
    setNotice('');
    try {
      const data = await apiRequest('/api/approval', 'POST', {
        thread_id: threadId, turn_id: message.turnId,
        approval_id: message.approvalId, approved
      });
      setMessages(historyToMessages(data.history || []));
    } catch (error) {
      setNotice(error.message + ' Use Load conversation to restore the saved state.');
    } finally {
      setLoading(false);
    }
  }

  async function refreshConversations() {
    try {
      const data = await apiRequest('/api/conversations');
      setConversations(data.conversations || []);
      setNotice(data.conversations?.length ? 'Select a saved conversation.' : 'No saved conversations.');
    } catch (error) { setNotice(error.message); }
  }

  async function resumeWorkflow() {
    setLoading(true);
    try {
      const data = await apiRequest(`/api/resume/${threadId}`, 'POST');
      setMessages(historyToMessages(data.history || []));
    } catch (error) { setNotice(error.message); }
    finally { setLoading(false); }
  }

  async function updatePreference(value, remove = false) {

    if (!token.trim() || loading) {
      return;
    }

    setLoading(true);
    setNotice('');

    try {

      const data = await apiRequest(

        '/api/memory',

        remove ? 'DELETE' : 'PUT',

        remove ? undefined : {
          revenue_basis: value
        }

      );

      setPreference(data.revenue_basis);

      setNotice(remove ? 'Saved preference removed.' : 'Long-term preference saved.');

    } catch (error) {

      setNotice(error.message);

    } finally {

      setLoading(false);

    }
  }


  function newConversation() {

    const newId = crypto.randomUUID();

    localStorage.setItem(
      'ledgerai.thread',
      newId
    );

    setThreadId(newId);
    setMessages([]);
    setQuestion('');

    setNotice('New conversation started.');

    // Long-term preference is intentionally retained.
  }


  async function copySQL(sql) {

    try {

      await navigator.clipboard.writeText(sql);

      setNotice('SQL copied successfully.');

    } catch {

      setNotice('Unable to copy SQL.');

    }
  }


  return (

    <div className="app">

      <aside>

        <h2>Agentic Text to SQL Copilot</h2>

        <p className="subtitle">
          Retail Data Copilot
        </p>

        <button
          className="new-chat"
          disabled={loading}
          onClick={newConversation}
        >
          + New conversation
        </button>


        <label htmlFor="token">
          Local access token
        </label>

        <input
          id="token"
          type="password"
          value={token}
          disabled={loading}
          onChange={e => { setToken(e.target.value); setMessages([]); setConversations([]); setPreference(''); }}
          placeholder="Access token"
        />


        <button
          className="secondary-button"
          disabled={loading || !token.trim()}
          onClick={() => loadHistory()}
        >
          Load conversation
        </button>


        <button className="secondary-button" disabled={loading || !token.trim()} onClick={refreshConversations}>Conversation history</button>
        {conversations.length > 0 && <select aria-label="Saved conversations" value="" disabled={loading} onChange={e => loadHistory(e.target.value)}>
          <option value="" disabled>Select conversation</option>
          {conversations.map(c => <option value={c.thread_id} key={c.thread_id}>{c.title}</option>)}
        </select>}
        <button className="secondary-button" disabled={loading || !token.trim() || pending} onClick={resumeWorkflow}>Resume interrupted workflow</button>
        <hr />
        <h3>Long-term memory</h3>

        <label htmlFor="preference">
          Revenue preference
        </label>

        <select
          id="preference"
          value={preference}
          disabled={loading || !token.trim()}
          onChange={e => updatePreference(e.target.value)}
        >

          <option value="" disabled>
            Load or select preference
          </option>

          <option value="ask">
            Ask for clarification
          </option>

          <option value="completed_orders">
            Completed orders revenue
          </option>

          <option value="paid_payments">
            Paid payments revenue
          </option>

        </select>

        <p className="small">
          Saved preferences apply across conversations.
        </p>
        <button className="secondary-button" disabled={loading || !token.trim()} onClick={() => updatePreference('ask', true)}>Clear saved preference</button>


        <hr />


        <h3>Short-term memory</h3>

        <p className="small">Conversation ID</p>

        <code className="thread-id">
          {threadId}
        </code>


        {notice && (

          <div className="notice" role="status">
            {notice}
          </div>

        )}


        <p className="workspace-label">
          Local development workspace
        </p>

      </aside>


      <main>

        <header>

          <h2>Retail Analytics</h2>

          <span className="read-only">
            Read-only assistant
          </span>

        </header>


        <section className="messages">

          {messages.length === 0 && (

            <div className="welcome">

              <h1>
                What would you like to discover?
              </h1>

              <p>
                Ask questions about customers,
                revenue, orders and products.
              </p>

              <div className="suggestions">

                {[
                  'What is the completed-orders revenue by city?',
                  'How many customers do we have?',
                  'What is the average product price?'
                ].map(example => (

                  <button
                    key={example}
                    disabled={loading}
                    onClick={() => setQuestion(example)}
                  >
                    {example}
                  </button>

                ))}

              </div>

            </div>

          )}


          {messages.map((message, index) => (

            <div
              key={index}
              className={`message ${message.role}`}
            >

              <strong>
                {message.role === 'user'
                  ? 'You'
                  : 'Agentic Text to SQL Copilot'}
              </strong>

              <p>{message.text}</p>


              {message.intent && (

                <span className="tag">
                  {message.intent}
                </span>

              )}


              {message.status && (

                <span className="tag">
                  {message.status}
                </span>

              )}


              {/* Memory-resolved question */}

              {message.resolvedQuestion && (

                <div className="memory-box">

                  <strong>Memory-resolved question</strong>

                  <p>{message.resolvedQuestion}</p>

                </div>

              )}


              {/* Retrieved tables */}

              {message.tables?.length > 0 && (

                <div className="details">

                  <strong>Retrieved tables</strong>

                  {message.tables.map(table => (

                    <div key={table}>
                      {table}
                    </div>

                  ))}

                </div>

              )}


              {/* Schema linking and BFS joins */}

              {message.joins?.length > 0 && (

                <details>

                  <summary>
                    Join relationships
                  </summary>

                  <pre>
                    {JSON.stringify(message.joins, null, 2)}
                  </pre>

                </details>

              )}


              {/* Structured SQL plan */}

              {message.plan?.tables?.length > 0 && (

                <details>

                  <summary>
                    Structured SQL plan
                  </summary>

                  <pre>
                    {JSON.stringify(message.plan, null, 2)}
                  </pre>

                </details>

              )}


              {/* Validated SQL */}

              {message.sql
                && ['awaiting_approval', 'completed', 'rejected', 'execution_error', 'sql_validated'].includes(message.status)
                && (

                <div className="sql-preview">

                  <div className="sql-header">

                    <strong>Validated SQL</strong>

                    <button
                      onClick={() => copySQL(message.sql)}
                    >
                      Copy SQL
                    </button>

                  </div>

                  <pre>
                    <code>{message.sql}</code>
                  </pre>

                  <span className="tag success">
                    AST validation passed
                  </span>

                  <p className="small">
                    Generation attempts: {message.attempts}
                  </p>

                  {message.status === 'awaiting_approval' && index === messages.length - 1 && <div className="approval-actions">
                    <p>This query will run only after your approval.</p>
                    <button disabled={loading} onClick={() => decide(message, true)}>Approve and run</button>
                    <button className="reject-button" disabled={loading} onClick={() => decide(message, false)}>Reject</button>
                  </div>}

                </div>

              )}


              {message.result && <div className="query-results">
                <strong>Query results</strong>
                <p className="small">{message.result.returned_row_count} rows returned | {message.result.duration_ms} ms{message.result.truncated ? ' | Results truncated' : ''}</p>
                <div className="table-scroll"><table>
                  <thead><tr>{message.result.columns.map((column, i) => <th key={i}>{column}</th>)}</tr></thead>
                  <tbody>{message.result.rows.map((row, i) => <tr key={i}>{row.map((value, j) => <td key={j}>{value === null ? 'NULL' : String(value)}</td>)}</tr>)}</tbody>
                </table></div>
              </div>}
              {message.validationError && (

                <div className="validation-error">

                  <strong>SQL validation failed</strong>

                  <p>{message.validationError}</p>

                  <p>
                    Attempts: {message.attempts}
                  </p>

                </div>

              )}

            </div>

          ))}


          {loading && (

            <div className="loading" role="status">

              <span className="spinner" />

              Running the workflow: resolving context, retrieving knowledge and checking the query...

            </div>

          )}

        </section>


        <form onSubmit={sendQuestion}>

          <input
            value={question}
            onChange={e => setQuestion(e.target.value)}
            placeholder="Ask your retail database..."
            maxLength={2000}
            disabled={loading || pending}
          />

          <button
            disabled={
              loading ||
              !token.trim() ||
              !question.trim() || pending
            }
          >
            {loading ? 'Processing...' : 'Send'}
          </button>

        </form>

      </main>

    </div>

  );
}
