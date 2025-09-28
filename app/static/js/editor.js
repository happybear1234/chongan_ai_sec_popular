(function () {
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
    ClassicEditor.create(textarea, {
      language: 'zh-cn',
      toolbar: {
        items: [
          'heading', '|',
          'bold', 'italic', 'underline', 'strikethrough', '|',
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
          { name: 'resizeImage:50', label: '50%', value: '50' },
          { name: 'resizeImage:75', label: '75%', value: '75' }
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
      table: {
        contentToolbar: [
          'tableColumn',
          'tableRow',
          'mergeTableCells',
          'tableProperties',
          'tableCellProperties'
        ]
      },
      placeholder: '在此输入文章正文，支持图片粘贴与缩进操作。'
    })
      .then((editor) => {
        textarea.dataset.editorInitialized = '1';
        editor.model.document.on('change:data', () => {
          textarea.value = editor.getData();
        });

        if (initialData && initialData.trim()) {
          editor.setData(initialData);
        }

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

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('textarea.js-rich-text').forEach((textarea) => {
      initEditor(textarea);
    });
  });
})();
