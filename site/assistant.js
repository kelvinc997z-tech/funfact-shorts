(() => {
  const byId=id=>document.getElementById(id);
  const formatDate=new Intl.DateTimeFormat("id-ID",{dateStyle:"medium",timeStyle:"short",timeZone:"Asia/Jakarta"});
  const element=(tag,text,className)=>{const node=document.createElement(tag);if(text)node.textContent=text;if(className)node.className=className;return node;};
  const showLogin=()=>location.reload();
  async function api(operation,input) {
    const response=await fetch("/api/assistant",input ? {
      method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({...input,operation}),
    } : {cache:"no-store"});
    const value=await response.json();
    if (!response.ok) throw Object.assign(new Error(value.error||"Asisten gagal dimuat."),{status:response.status});
    return value;
  }
  const chat=byId('assistant-chat-form');
  const request=byId('assistant-request-form');
  const connection=byId('assistant-connection');
  const chatStatus=byId('assistant-chat-status');
  const requestStatus=byId('assistant-request-status');
  const feed=byId('assistant-messages');
  const backlog=byId('assistant-requests');
  const send=chat.querySelector('button');
  let asking=false;
  let reading=0;
  const roles={user:'Kamu',assistant:'Asisten',error:'Chat AI'};
  const states={received:'Diterima',in_progress:'Dikerjakan',completed:'Selesai'};

  function renderMessages(rows) {
    byId("assistant-welcome").hidden=rows.length>0;
    feed.replaceChildren(...rows.map(row=>{
      const item=element('li','', 'assistant-message '+(roles[row.role]?row.role:'assistant'));
      item.append(element('small',roles[row.role] ?? 'Pesan'),element('p',row.text));
      return item;
    }));
    const scroll=byId('assistant-chat-scroll');
    scroll.scrollTop=scroll.scrollHeight;
  }

  function requestRow(row) {
    const item=element('li','','assistant-request');
    item.append(element('strong',states[row.status] ?? row.status),element('small',formatDate.format(row.updated)+' WIB'),element('p',row.text));
    if (row.reply) item.append(element('small','Balasan'),element('p',row.reply));
    const edit=element('details');
    edit.append(element('summary','Perbarui status'));
    const form=element('form','','assistant-form');
    const option=element('select');
    option.setAttribute('aria-label','Status permintaan');
    for (const [value,label] of Object.entries(states)) option.add(new Option(label,value,value===row.status,value===row.status));
    const reply=element('textarea');
    reply.setAttribute('aria-label','Balasan permintaan');
    reply.placeholder='Catatan status atau balasan';
    reply.maxLength=3500;
    reply.required=true;
    reply.value=row.reply ?? '';
    const submit=element('button','Simpan status');
    submit.type='submit';
    form.append(option,reply,submit);
    edit.append(form);
    item.append(edit);
    form.addEventListener('submit',async event=>{
      event.preventDefault();
        submit.disabled=true;
      try {
        await api('reply',{id:row.id,status:option.value,reply:reply.value});
          requestStatus.textContent='Status permintaan diperbarui.';
        await window.loadDrackAssistant();
      } catch (error) {
          if (error.status===401) showLogin();
        else requestStatus.textContent=error.message;
      } finally {submit.disabled=false;}
    });
    return item;
  }

  window.loadDrackAssistant=async()=>{
    const fetchVersion=++reading;
    try {
      const data=await api();
      if (fetchVersion!==reading) return;
      connection.textContent=data.enabled?'Terhubung · menggunakan snapshot dashboard':'Chat AI belum terhubung';
      if (!asking) renderMessages(data.messages);
      send.disabled=!data.enabled||asking;
      backlog.replaceChildren(...(data.items.length?data.items.map(requestRow):[element('li','Belum ada permintaan.','empty-schedule')]));
    } catch (error) {
      if (fetchVersion!==reading) return;
      if (error.status===401) showLogin();
      else connection.textContent=error.message;
    }
  };

  chat.addEventListener('submit',async event=>{
    event.preventDefault();
    const message=chat.elements.text.value.trim();
    if (!message || asking) return;
    asking=true;
    send.disabled=true;
    chatStatus.textContent='Menunggu jawaban…';
    try {
      const data=await api('chat',{text:message});
      renderMessages(data.messages);
      chat.reset();
      chatStatus.textContent='';
    } catch (error) {
      if (error.status===401) showLogin();
      else chatStatus.textContent=error.message;
    } finally {
      asking=false;send.disabled=false;
    }
  });

  request.addEventListener('submit',async event=>{
    event.preventDefault();
    const message=request.elements.text.value.trim();
    const button=request.querySelector('button');
    if (!message || button.disabled) return;
    button.disabled=true;
    requestStatus.textContent='';
    try {
      const {item}=await api('request',{text:message});
      request.reset();
      requestStatus.textContent='Permintaan tersimpan.';
      backlog.querySelector('.empty-schedule')?.remove();
      backlog.prepend(requestRow(item));
      await window.loadDrackAssistant();
    } catch (error) {
      if (error.status===401) showLogin();
      else requestStatus.textContent=error.message;
    } finally {button.disabled=false;}
  });

  byId('assistant-reload').addEventListener('click',window.loadDrackAssistant);
  const dialog=byId('assistant-view');
  const launcher=byId('reqfab');
  const tabs=[byId('assistant-chat-tab'),byId('assistant-request-tab')];
  const selectTab=index=>{
    tabs.forEach((tab,i)=>{
      tab.setAttribute('aria-selected',String(index===i));
      tab.tabIndex=index===i?0:-1;
      byId(tab.getAttribute('aria-controls')).hidden=index!==i;
    });
  };
  tabs.forEach((tab,index)=>{
    tab.addEventListener('click',()=>selectTab(index));
    tab.addEventListener('keydown',event=>{
      if (!['ArrowLeft','ArrowRight','Home','End'].includes(event.key)) return;
      event.preventDefault();
      const next=event.key==='Home'?0:event.key==='End'?1:1-index;
      selectTab(next);
      tabs[next].focus();
    });
  });
  dialog.querySelectorAll('[data-prompt]').forEach(button=>button.addEventListener('click',()=>{
    chat.elements.text.value=button.dataset.prompt;
    chat.elements.text.focus();
  }));
  const open=()=>{
    if (dialog.open) return;
    dialog.showModal();
    launcher.setAttribute('aria-expanded','true');
    tabs.find(tab=>tab.getAttribute('aria-selected')==='true').focus();
    window.loadDrackAssistant();
  };
  launcher.addEventListener('click',open);
  byId('assistant-close').addEventListener('click',()=>dialog.close());
  dialog.addEventListener('close',()=>{
    launcher.setAttribute('aria-expanded','false');
    launcher.focus({preventScroll:true});
  });
  if (location.hash==='#asisten') open();
})();
