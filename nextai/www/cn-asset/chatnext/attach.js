window['__chatnext_app_origin'] = '{{chatnext_app_origin}}'
import(`https://unpkg.com/chatnext-assistant@{{chatnext_ui_version}}/dist/attach.js`)

const styleLinks = [
    `https://unpkg.com/chatnext-assistant@{{chatnext_ui_version}}/dist/index.css`,
    'https://cdn.form.io/formiojs/formio.full.min.css',
    'https://stackpath.bootstrapcdn.com/bootstrap/4.1.3/css/bootstrap.min.css'
]

for (const styleLink of styleLinks){
    const link = document.createElement('link')
    link.rel = 'stylesheet'
    link.href = styleLink
    document.head.appendChild(link)
}
