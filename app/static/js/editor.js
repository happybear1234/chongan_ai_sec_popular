(function () {
  const EDITOR_REGISTRY = new Map();
  function getEditorConstructor() {
    if (window.CKEDITOR && window.CKEDITOR.ClassicEditor) {
      return window.CKEDITOR.ClassicEditor;
    }
    if (window.ClassicEditor) {
      return window.ClassicEditor;
    }
    return null;
  }

  function getCsrfToken() {
    const token = document.querySelector('meta[name="csrf-token"]');
    return token ? token.getAttribute('content') : '';
  }

  function initEditor(textarea) {
    const ClassicEditor = getEditorConstructor();
    if (!ClassicEditor) {
      console.warn('ClassicEditor 未加载');
      textarea.style.display = 'block';
      textarea.classList.add('form-control');
      return;
    }

    const initialData = textarea.value;
    console.log('[editor] init', textarea.id, 'initial length', initialData.length);
    ClassicEditor.create(textarea, {
      language: 'zh-cn',
      toolbar: {
        items: [
          'heading', 'style', '|',
          'bold', 'italic', 'underline', 'strikethrough', '|',
          'removeFormat', 'fontSize', 'fontFamily', '|',
          'alignment', 'indent', 'outdent', '|',
          'bulletedList', 'numberedList', 'todoList', '|',
          'link', 'blockQuote', 'insertTable', '|',
          'imageUpload', 'imageInsert', 'mediaEmbed', '|',
          'undo', 'redo'
        ],
        shouldNotGroupWhenFull: true
      },
      heading: {
        options: [
          { model: 'paragraph', title: '正文', class: 'ck-heading_paragraph' },
          { model: 'heading1', view: 'h1', title: '标题 1', class: 'ck-heading_heading1' },
          { model: 'heading2', view: 'h2', title: '标题 2', class: 'ck-heading_heading2' },
          { model: 'heading3', view: 'h3', title: '标题 3', class: 'ck-heading_heading3' },
          { model: 'heading4', view: 'h4', title: '标题 4', class: 'ck-heading_heading4' }
        ]
      },
      fontSize: {
        options: [
          'default',
          12,
          14,
          16,
          18,
          20,
          24,
          28
        ],
        supportAllValues: false
      },
      style: {
        definitions: [
          {
            name: '正文（默认）',
            element: 'p'
          },
          {
            name: '首行缩进',
            element: 'p',
            classes: [ 'indent-first' ]
          },
          {
            name: '取消缩进',
            element: 'p',
            classes: [ 'indent-reset' ]
          },
          {
            name: '重点段落',
            element: 'p',
            classes: [ 'lead' ]
          }
        ]
      },
      indentBlock: {
        offset: 2,
        unit: 'em'
      },
      list: {
        properties: {
          styles: true,
          startIndex: true,
          reversed: true
        }
      },
      simpleUpload: {
        uploadUrl: '/admin/uploads',
        headers: {
          'X-CSRFToken': getCsrfToken()
        }
      },
      htmlSupport: {
        allow: [
          {
            name: /.*/,
            attributes: true,
            classes: true,
            styles: true
          }
        ]
      },
      image: {
        styles: ['alignLeft', 'alignCenter', 'alignRight'],
        resizeUnit: '%',
        resizeOptions: [
          { name: 'resizeImage:original', label: '原始大小', value: null },
          { name: 'resizeImage:100', label: '100%', value: '100' },
          { name: 'resizeImage:75', label: '75%', value: '75' },
          { name: 'resizeImage:50', label: '50%', value: '50' }
        ],
        toolbar: [
          'imageStyle:alignLeft',
          'imageStyle:alignCenter',
          'imageStyle:alignRight',
          '|',
          'resizeImage',
          'toggleImageCaption',
          'imageTextAlternative'
        ]
      },
      link: {
        addTargetToExternalLinks: true,
        defaultProtocol: 'https://'
      },
      table: {
        contentToolbar: [
          'tableColumn',
          'tableRow',
          'mergeTableCells',
          'tableProperties',
          'tableCellProperties'
        ]
      },
      removePlugins: [
        'RealTimeCollaborativeEditing',
        'RealTimeCollaborativeTrackChanges',
        'RealTimeCollaborativeComments',
        'RealTimeCollaborativeRevisionHistory',
        'PresenceList',
        'Comments',
        'CommentsInbox',
        'Annotations',
        'AnnotationsUIs',
        'TrackChanges',
        'TrackChangesData',
        'TrackChangesEditing',
        'RevisionHistory',
        'DocumentOutline',
        'DocumentOutlineEditing',
        'DocumentOutlineUI',
        'SlashCommand',
        'Template',
        'TemplateEditing',
        'ContentTemplates',
        'CaseChange',
        'WProofreader',
        'ImportWord',
        'ExportWord',
        'ExportPdf',
        'CKBox',
        'CKFinder',
        'EasyImage',
        'Pagination',
        'AIAssistant',
        'TableOfContents',
        'TableOfContentsUI',
        'TableOfContentsEditing',
        'PasteFromOfficeEnhanced',
        'FormatPainter'
      ],
      placeholder: '在此输入文章正文，支持图片粘贴与缩进操作。'
    })
      .then((editor) => {
        EDITOR_REGISTRY.set(textarea, editor);
        textarea.dataset.editorInitialized = '1';
        editor.model.document.on('change:data', () => {
          syncTextareaValue(textarea, editor);
        });

        if (initialData && initialData.trim()) {
          editor.setData(initialData);
        }

        // 在创建后立即同步一次，确保新建时表单有值
        syncTextareaValue(textarea, editor);

        const editableRoot = editor.editing.view.document.getRoot();
        editor.editing.view.change((writer) => {
          writer.setStyle('min-height', '420px', editableRoot);
          writer.setStyle('font-size', '16px', editableRoot);
          writer.setStyle('line-height', '1.7', editableRoot);
          writer.setStyle('padding', '1rem', editableRoot);
        });

      })
      .catch((error) => {
        console.error('编辑器初始化失败:', error);
        textarea.style.display = 'block';
        textarea.classList.add('form-control');
        textarea.style.minHeight = '420px';
      });
  }

  function syncTextareaValue(textarea, editor) {
    if (!textarea || !editor) {
      return;
    }
    const data = editor.getData();
    console.log('[editor] sync value', textarea.id, 'length', data.length);
    textarea.value = data;

    updateHiddenStore(textarea, data);
  }

  async function syncEditorsForForm(form) {
    const tasks = [];
    EDITOR_REGISTRY.forEach((editor, textarea) => {
      if (form.contains(textarea)) {
        tasks.push(prepareEditorContentForSubmit(editor, textarea));
      }
    });
    await Promise.all(tasks);
  }

  async function prepareEditorContentForSubmit(editor, textarea) {
    let data = editor.getData();
    if (!data) {
      textarea.value = '';
      updateHiddenStore(textarea, '');
      return;
    }
    if (data.includes('src="data:')) {
      console.log('[editor] found data URIs, uploading...');
      data = await replaceDataUriImages(data);
      editor.setData(data);
    }
    textarea.value = data;
    updateHiddenStore(textarea, data);
  }

  function updateHiddenStore(textarea, value) {
    const form = textarea.closest('form');
    if (!form) {
      return;
    }
    const selector = `[data-rich-text-store-for="${textarea.id}"]`;
    let store = form.querySelector(selector);
    if (!store && textarea.name) {
      store = form.querySelector(`input[name="${textarea.name}_html"]`);
    }
    if (!store) {
      store = form.querySelector('input[name="body_html"]');
    }
    if (store) {
      store.value = value;
    }
  }

  async function replaceDataUriImages(html) {
    const parser = new DOMParser();
    const doc = parser.parseFromString(html, 'text/html');
    const images = Array.from(doc.querySelectorAll('img[src^="data:"]'));
    for (const img of images) {
      const dataUri = img.getAttribute('src');
      const uploadedUrl = await uploadDataUriImage(dataUri);
      if (uploadedUrl) {
        img.setAttribute('src', uploadedUrl);
      }
    }
    return doc.body.innerHTML;
  }

  async function uploadDataUriImage(dataUri) {
    try {
      const parsed = parseDataUri(dataUri);
      if (!parsed) {
        return null;
      }
      const { blob, extension } = parsed;
      const formData = new FormData();
      const filename = `pasted-${Date.now()}.${extension}`;
      formData.append('upload', blob, filename);
      const response = await fetch('/admin/uploads', {
        method: 'POST',
        body: formData,
        headers: {
          'X-CSRFToken': getCsrfToken(),
        },
      });
      if (!response.ok) {
        console.error('Image upload failed with status', response.status);
        return null;
      }
      const result = await response.json();
      return result.url || result.default || null;
    } catch (error) {
      console.error('Failed to upload image', error);
      return null;
    }
  }

  function parseDataUri(dataUri) {
    const match = /^data:(.*?);base64,(.*)$/.exec(dataUri);
    if (!match) {
      return null;
    }
    const mime = match[1] || 'image/png';
    const base64 = match[2];
    const binary = atob(base64);
    const array = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i += 1) {
      array[i] = binary.charCodeAt(i);
    }
    const blob = new Blob([array], { type: mime });
    const extensionMatch = /\/([a-zA-Z0-9]+)/.exec(mime);
    const extension = extensionMatch ? extensionMatch[1] : 'png';
    return { blob, extension };
  }

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('textarea.js-rich-text').forEach((textarea) => {
      initEditor(textarea);
    });

    document.body.addEventListener(
      'submit',
      (event) => {
        if (!(event.target instanceof HTMLFormElement)) {
          return;
        }
        event.preventDefault();
        const form = event.target;
        syncEditorsForForm(form)
          .then(() => {
            form.submit();
          })
          .catch((error) => {
            console.error('Failed to prepare editor content', error);
            alert('无法上传粘贴的图片，请重试或手动上传。');
          });
      },
      true
    );
  });
})();
