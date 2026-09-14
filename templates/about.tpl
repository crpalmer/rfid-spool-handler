{% args model %}
<html>
{% include "head.partial" %}
    <body>
{% include "body-start.tpl" 'about', model %}
        <h1>About</h1>
        <h2>Version: 0.1</h2>
        <p>
            (c) 2026 Christopher R. Palmer, source code/issues: <a href="http://github.com/crpalmer/rfid-spool-handler.git">git</a></p>
        </p>
        <h2>Backup / Restore Data</h2>
        <p><a href="/backup">Download Backup Data</a></p>
        <form id="restore">
            <input type="file" id="file" name="file" />
            <input type="submit" value="Restore Backup" />
        </form>
        <script>
            async function upload_for_restore(ev) {
                ev.preventDefault();
                const file = document.getElementById('file').files[0];
                if (!file) {
                    return;
                }
                await fetch('/restore', {
                    method: 'POST',
                    body: file,
                    headers: {
                         'Content-Type': 'application/json',
                         'Content-Disposition': `attachment; filename="${file.name}"`,
                    },
                }).then(res => {
                    console.log('Upload accepted');
                    window.location.href = '/about';
                });
            }
            document.getElementById('restore').addEventListener('submit', upload_for_restore);
        </script>
    </body>
</html>
