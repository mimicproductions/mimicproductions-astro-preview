import {getForm} from './vendor/wixforms/forms';
import {createFormStore, FORM_ERROR} from './vendor/wixforms/form-store';
import config from './data/enquiry-config.json';
for(const host of document.querySelectorAll<HTMLFormElement>('form[data-mp-enquiry]')){
 const fields=host.querySelector<HTMLElement>('.mp-form-fields')!,status=host.querySelector<HTMLElement>('.mp-form-status')!,submit=host.querySelector<HTMLButtonElement>('button[type=submit]')!;
 let attempted=false,signature='',store:any;const touched=new Set<string>();
 const showError=()=>{status.textContent='The form could not connect. Please try again, or email info@mimicproductions.com.';submit.disabled=true;};
 function start(){if(host.dataset.started)return;host.dataset.started='true';const formId=host.dataset.formId||config.formId;getForm(formId).then(form=>{
  store=createFormStore({formId,initialForm:form});
  store.subscribe((state:any)=>{
   if(state.outcome){host.replaceChildren();const success=document.createElement('p');success.className='mp-form-success';success.setAttribute('role','status');success.textContent=host.dataset.successMessage||state.outcome.message||'Thank you. Your enquiry has been submitted.';host.append(success);if(host.closest('dialog')){host.closest('dialog')!.classList.add('mp-dialog-submitted');success.tabIndex=-1;success.focus();}if(state.outcome.url&&!host.hasAttribute('data-stay-on-page'))location.assign(state.outcome.url);return;}
   if(state.closed){status.textContent=state.form?.disabledMessage||'This form is no longer accepting enquiries.';submit.disabled=true;return;}
   if(!state.form)return;
   const sig=JSON.stringify(state.form.fields.map((f:any)=>[f.target,f.control,f.label,f.required,f.choices]));
   if(sig!==signature){signature=sig;fields.replaceChildren();for(const f of state.form.fields){if(f.hidden)continue;const wrap=document.createElement('div');wrap.className='mp-form-field';if(f.control==='textarea')wrap.classList.add('mp-form-field-wide');if(f.control==='checkbox')wrap.classList.add('mp-form-checkbox','mp-form-field-wide');const id=host.id+'-'+f.target;const label=document.createElement('label');label.htmlFor=id;label.textContent=f.label+(f.required?' *':'');wrap.append(label);let input:HTMLInputElement|HTMLTextAreaElement|HTMLSelectElement;
    if(f.control==='textarea'){input=document.createElement('textarea');input.rows=5;}else if(f.control==='select'){input=document.createElement('select');for(const c of f.choices){const o=document.createElement('option');o.value=c.value;o.textContent=c.label;input.append(o);}}else{input=document.createElement('input');input.type=({phone:'tel',checkbox:'checkbox',datetime:'datetime-local'} as any)[f.control]||(['email','url','number','date','time','password','file'].includes(f.control)?f.control:'text');}
    input.id=id;input.name=f.target;input.required=f.required;input.disabled=f.readOnly;input.placeholder=f.placeholder||'';if(f.validation.maxLength)input.setAttribute('maxlength',String(f.validation.maxLength));input.setAttribute('aria-describedby',id+'-error');const error=document.createElement('span');error.id=id+'-error';error.className='mp-field-error';input.addEventListener('input',()=>store.setValue(f.target,input instanceof HTMLInputElement&&input.type==='checkbox'?input.checked:input.value));input.addEventListener('blur',()=>{touched.add(f.target);store.validate()});wrap.append(input,error);fields.append(wrap);}}
   for(const f of state.form.fields){const control=host.elements.namedItem(f.target) as HTMLInputElement;if(!control)continue;const error=(attempted||touched.has(f.target))?state.errors[f.target]||'':'';host.querySelector('#'+CSS.escape(control.id+'-error'))!.textContent=error;control.setAttribute('aria-invalid',String(!!error));}
   status.textContent=state.errors[FORM_ERROR]||'';submit.disabled=state.loading;submit.textContent=state.loading?'Sending…':state.form.submitText||'Send enquiry';
  });
  store.start();
  store.setValues(store.getState().values);
 }).catch(showError);}
 if(host.closest('dialog')){host.addEventListener('mp-form-open',start);if((host.closest('dialog') as HTMLDialogElement).open)start();}else start();
 host.addEventListener('submit',async e=>{e.preventDefault();if(!store)return;attempted=true;await store.submit(e);const invalid=host.querySelector<HTMLElement>('[aria-invalid=true]');invalid?.focus();});
}
