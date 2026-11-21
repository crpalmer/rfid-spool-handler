{% args model %}
<html>
{% include "head.tpl" %}
<body>
{% include "body-start.tpl" 'filament', model %}
    <h1>Add Filament</h1>
    {% include "filament-form.tpl" '/filament/add', model.get_last_scanned_filament() %}
{% include "body-end.tpl" %}
</body>
</html>
