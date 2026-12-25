/**
 * Stock Sector Dashboard - Google Drive bridge
 *
 * The script runs as your Google account. It accepts only requests containing
 * the shared secret configured in Script Properties.
 *
 * Script Properties required:
 *   DRIVE_FOLDER_ID = 1zALcsw03YlpXwVtFduPL_8QUySZMhC81
 *   ACCESS_TOKEN    = a long random secret you create
 */

function initializeSettings() {
  var props = PropertiesService.getScriptProperties();
  var token = Utilities.getUuid() + Utilities.getUuid();
  props.setProperty('DRIVE_FOLDER_ID', '1zALcsw03YlpXwVtFduPL_8QUySZMhC81');
  props.setProperty('ACCESS_TOKEN', token);
  Logger.log('Copy this private token into GitHub and Streamlit secrets: ' + token);
}

function jsonOutput_(payload) {
  return ContentService
    .createTextOutput(JSON.stringify(payload))
    .setMimeType(ContentService.MimeType.JSON);
}

function settings_() {
  var props = PropertiesService.getScriptProperties();
  var folderId = props.getProperty('DRIVE_FOLDER_ID');
  var token = props.getProperty('ACCESS_TOKEN');
  if (!folderId || !token) {
    throw new Error('Set DRIVE_FOLDER_ID and ACCESS_TOKEN in Script Properties.');
  }
  return { folder: DriveApp.getFolderById(folderId), token: token };
}

function authorized_(provided, expected) {
  return Boolean(provided && expected && provided === expected);
}

function doPost(e) {
  try {
    var settings = settings_();
    var body = JSON.parse((e.postData && e.postData.contents) || '{}');
    if (!authorized_(body.token, settings.token)) {
      return jsonOutput_({ ok: false, error: 'Unauthorized request.' });
    }
    if (body.action !== 'upload') {
      return jsonOutput_({ ok: false, error: 'Unsupported action.' });
    }

    var filename = String(body.filename || '');
    if (!/^[A-Za-z0-9 _&().-]+\.xlsx$/i.test(filename)) {
      return jsonOutput_({ ok: false, error: 'Invalid workbook filename.' });
    }
    if (!body.data) {
      return jsonOutput_({ ok: false, error: 'Workbook data is missing.' });
    }

    var bytes = Utilities.base64Decode(body.data);
    var blob = Utilities.newBlob(
      bytes,
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      filename
    );

    // Keep one current file per workbook name; remove older duplicates.
    var existing = settings.folder.getFilesByName(filename);
    while (existing.hasNext()) {
      existing.next().setTrashed(true);
    }
    settings.folder.createFile(blob);
    return jsonOutput_({ ok: true, filename: filename });
  } catch (err) {
    return jsonOutput_({ ok: false, error: String(err) });
  }
}

function doGet(e) {
  try {
    var settings = settings_();
    var params = (e && e.parameter) || {};
    if (!authorized_(params.token, settings.token)) {
      return jsonOutput_({ ok: false, error: 'Unauthorized request.' });
    }

    if (params.action === 'list') {
      var files = [];
      var iterator = settings.folder.getFiles();
      while (iterator.hasNext()) {
        var file = iterator.next();
        if (!file.isTrashed() && file.getName().toLowerCase().endsWith('.xlsx')) {
          files.push(file.getName());
        }
      }
      files.sort();
      return jsonOutput_({ ok: true, files: files });
    }

    if (params.action === 'download') {
      var filename = String(params.filename || '');
      if (!/^[A-Za-z0-9 _&().-]+\.xlsx$/i.test(filename)) {
        return jsonOutput_({ ok: false, error: 'Invalid workbook filename.' });
      }
      var matches = settings.folder.getFilesByName(filename);
      if (!matches.hasNext()) {
        return jsonOutput_({ ok: false, error: 'File not found: ' + filename });
      }
      var file = matches.next();
      var encoded = Utilities.base64Encode(file.getBlob().getBytes());
      return jsonOutput_({ ok: true, filename: filename, data: encoded });
    }

    return jsonOutput_({ ok: false, error: 'Unsupported action.' });
  } catch (err) {
    return jsonOutput_({ ok: false, error: String(err) });
  }
}
