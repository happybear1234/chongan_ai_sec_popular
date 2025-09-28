(function(){
  const initEditor = (textarea) => {
    if (!window.ClassicEditor) {
      console.warn('ClassicEditor 未加载');
      return;
    }
    
    ClassicEditor
      .create(textarea, {
        language: 'zh-cn',
        toolbar: {
          items: [
            'heading', '|',
            'bold', 'italic', 'underline', '|',
            'indent', 'outdent', '|',
            'bulletedList', 'numberedList', '|',
            'link', 'blockquote', '|',
            'imageUpload', '|',
            'undo', 'redo'
          ]
        },
        // 配置Tab键行为用于缩进，而不是跳转控件
        tabKeyNavigation: false,
        // 配置缩进
        indent: {
          offset: 2, // 每次缩进2个字符
          unit: 'em'
        },
        // 确保缩进功能正常工作
        indentation: {
          offset: 20,
          unit: 'px'
        },
        heading: {
          options: [
            { model: 'paragraph', title: '正文' },
            { model: 'heading1', view: 'h1', title: '标题 1' },
            { model: 'heading2', view: 'h2', title: '标题 2' },
            { model: 'heading3', view: 'h3', title: '标题 3' }
          ]
        },
        simpleUpload: {
          uploadUrl: '/admin/uploads',
          headers: {
            'X-CSRFToken': getCsrfToken()
          }
        }
      })
      .then(editor => {
        // 设置编辑器样式
        editor.editing.view.change(writer => {
          writer.setStyle('min-height', '400px', editor.editing.view.document.getRoot());
          writer.setStyle('font-size', '16px', editor.editing.view.document.getRoot());
          writer.setStyle('line-height', '1.6', editor.editing.view.document.getRoot());
        });
        
        // 增强的粘贴图片支持
        editor.editing.view.document.on('paste', (evt, data) => {
          console.log('粘贴事件触发，检查图片数据...');
          
          let imageFound = false;
          
          // 方法1: 检查剪贴板文件（适用于拖拽和文件粘贴）
          if (data.dataTransfer && data.dataTransfer.files) {
            const files = Array.from(data.dataTransfer.files);
            const imageFiles = files.filter(file => file.type.startsWith('image/'));
            console.log('剪贴板文件检查:', files.length, '个文件，', imageFiles.length, '个图片');
            
            if (imageFiles.length > 0) {
              evt.stop();
              imageFound = true;
              imageFiles.forEach(file => {
                console.log('处理粘贴图片:', file.name, '大小:', (file.size / 1024).toFixed(2) + 'KB');
                handleImageUpload(editor, file);
              });
            }
          }
          
          // 方法2: 检查clipboardData文件（适用于某些浏览器的粘贴）
          if (!imageFound && data.clipboardData && data.clipboardData.files) {
            const files = Array.from(data.clipboardData.files);
            const imageFiles = files.filter(file => file.type.startsWith('image/'));
            console.log('clipboardData文件检查:', files.length, '个文件，', imageFiles.length, '个图片');
            
            if (imageFiles.length > 0) {
              evt.stop();
              imageFound = true;
              imageFiles.forEach(file => {
                console.log('处理clipboardData图片:', file.name);
                handleImageUpload(editor, file);
              });
            }
          }
          
          // 方法3: 检查剪贴板中的图片数据（适用于截图粘贴）
          if (!imageFound && data.clipboardData && data.clipboardData.items) {
            const items = Array.from(data.clipboardData.items);
            const imageItems = items.filter(item => item.type.startsWith('image/'));
            console.log('剪贴板items检查:', items.length, '个items，', imageItems.length, '个图片items');
            
            if (imageItems.length > 0) {
              evt.stop();
              imageFound = true;
              imageItems.forEach(item => {
                const file = item.getAsFile();
                if (file) {
                  console.log('处理剪贴板图片item:', file.type);
                  handleImageUpload(editor, file);
                }
              });
            }
          }
          
          if (imageFound) {
            console.log('发现并处理了粘贴的图片');
          } else {
            console.log('未发现粘贴的图片数据，使用默认粘贴行为');
          }
        }, { priority: 'high' });
        
        // 添加拖拽支持
        editor.editing.view.document.on('dragover', (evt, data) => {
          data.preventDefault();
        });
        
        editor.editing.view.document.on('drop', (evt, data) => {
          data.preventDefault();
          if (data.dataTransfer && data.dataTransfer.files) {
            const files = Array.from(data.dataTransfer.files);
            files.forEach(file => {
              if (file.type.startsWith('image/')) {
                handleImageUpload(editor, file);
              }
            });
          }
        });
        
        // 监听编辑器内容变化，同步到textarea
        editor.model.document.on('change:data', () => {
          textarea.value = editor.getData();
        });
        
        // 如果textarea有初始内容，设置到编辑器
        if (textarea.value.trim()) {
          editor.setData(textarea.value);
        }
        
        // 强制启用缩进功能 - 使用多重方法确保功能正常
        setTimeout(() => {
          try {
            // 方法1: 强制设置命令状态
            const indentCommand = editor.commands.get('indent');
            const outdentCommand = editor.commands.get('outdent');
            
            if (indentCommand) {
              // 强制启用缩进命令
              Object.defineProperty(indentCommand, 'isEnabled', {
                get: function() { return true; },
                set: function(value) { /* 忽略设置 */ }
              });
              indentCommand.refresh();
              console.log('缩进命令已强制启用');
            }
            
            if (outdentCommand) {
              // 强制启用取消缩进命令
              Object.defineProperty(outdentCommand, 'isEnabled', {
                get: function() { return true; },
                set: function(value) { /* 忽略设置 */ }
              });
              outdentCommand.refresh();
              console.log('取消缩进命令已强制启用');
            }
            
            // 方法2: 直接绑定工具栏按钮事件
            setTimeout(() => {
              const toolbarButtons = document.querySelectorAll('.ck-button');
              toolbarButtons.forEach(button => {
                if (button.getAttribute('title') === '增加缩进' || button.getAttribute('title') === 'Indent') {
                  button.addEventListener('click', (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    try {
                      editor.execute('indent');
                      console.log('缩进按钮点击成功');
                    } catch (error) {
                      console.warn('缩进按钮点击失败:', error);
                    }
                  });
                  console.log('缩进按钮事件已绑定');
                }
                
                if (button.getAttribute('title') === '减少缩进' || button.getAttribute('title') === 'Outdent') {
                  button.addEventListener('click', (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    try {
                      editor.execute('outdent');
                      console.log('取消缩进按钮点击成功');
                    } catch (error) {
                      console.warn('取消缩进按钮点击失败:', error);
                    }
                  });
                  console.log('取消缩进按钮事件已绑定');
                }
              });
            }, 500);
            
          } catch (error) {
            console.error('缩进功能初始化失败:', error);
          }
        }, 200);
        
        // 键盘事件处理 - 确保Tab键缩进正常工作
        editor.editing.view.document.on('keydown', (evt, data) => {
          if (data.domEvent.key === 'Tab') {
            // 强制阻止Tab键默认行为
            data.domEvent.preventDefault();
            data.domEvent.stopPropagation();
            
            // 使用多种方法尝试执行缩进
            let success = false;
            
            try {
              if (data.domEvent.shiftKey) {
                editor.execute('outdent');
                success = true;
              } else {
                editor.execute('indent');
                success = true;
              }
              console.log('Tab键缩进执行成功');
            } catch (error) {
              console.warn('Tab键缩进执行失败:', error);
              
              // 备用方法：使用命令方式
              try {
                const command = data.domEvent.shiftKey ? 'outdent' : 'indent';
                editor.execute(command);
                success = true;
                console.log('Tab键缩进备用方法成功');
              } catch (error2) {
                console.error('Tab键缩进备用方法也失败:', error2);
              }
            }
            
            evt.stop();
            return false;
          }
        }, { priority: 'highest' });
        
        console.log('编辑器初始化成功');
      })
      .catch(error => {
        console.error('编辑器初始化失败:', error);
        // 显示错误提示并启用基础文本编辑器
        const errorMsg = document.createElement('div');
        errorMsg.className = 'alert alert-warning';
        errorMsg.innerHTML = `
          <strong>编辑器加载失败，将使用基础文本编辑器</strong><br>
          <small>错误信息: ${error.message || '网络连接问题'}</small><br>
          <button type="button" class="btn btn-sm btn-outline-primary mt-2" onclick="location.reload()">
            重新加载页面
          </button>
        `;
        
        // 在textarea前插入错误信息
        if (textarea.parentNode) {
          textarea.parentNode.insertBefore(errorMsg, textarea);
        }
        
        // 显示基础文本编辑器
        textarea.style.display = 'block';
        textarea.style.height = '400px';
        textarea.style.width = '100%';
        textarea.className += ' form-control';
        
        // 添加使用提示
        const usageTip = document.createElement('div');
        usageTip.className = 'form-text text-muted';
        usageTip.innerHTML = `
          <i class="bi bi-info-circle"></i> 
          基础编辑模式：您可以直接输入文本，支持HTML标签。建议刷新页面尝试重新加载富文本编辑器。
        `;
        
        if (textarea.parentNode) {
          textarea.parentNode.appendChild(usageTip);
        }
      });
  };

  // 处理图片上传
  function handleImageUpload(editor, file) {
    if (!file || !file.type.startsWith('image/')) {
      console.log('不是图片文件:', file ? file.type : 'null');
      return;
    }
    
    console.log('开始上传图片:', file.name, '大小:', (file.size / 1024).toFixed(2) + 'KB');
    
    const formData = new FormData();
    formData.append('upload', file);
    
    const csrfToken = getCsrfToken();
    console.log('CSRF Token:', csrfToken ? 'Found' : 'Not found');
    
    // 显示上传状态
    const uploadNotification = showNotification('正在上传图片...', 'info');
    
    fetch('/admin/uploads', {
      method: 'POST',
      body: formData,
      headers: {
        'X-CSRFToken': csrfToken
      }
    })
    .then(response => {
      console.log('服务器响应状态:', response.status);
      return response.json();
    })
    .then(result => {
      console.log('上传结果:', result);
      if (result.uploaded && result.url) {
        // 插入图片到编辑器 - 使用多种方法确保成功
        const insertImageMethods = [
          // 方法1: 使用官方的Image插件
          () => {
            return new Promise((resolve, reject) => {
              try {
                editor.model.change(writer => {
                  const selection = editor.model.document.selection;
                  const insertPosition = selection.getFirstPosition();
                  const imageElement = writer.createElement('image', { src: result.url });
                  editor.model.insertContent(imageElement, insertPosition);
                  resolve(true);
                });
              } catch (error) {
                reject(error);
              }
            });
          },
          
          // 方法2: 使用HTML插入（更兼容）
          () => {
            return new Promise((resolve, reject) => {
              try {
                const html = `
                  <figure class="image">
                    <img src="${result.url}" alt="上传的图片" style="max-width: 80%; height: auto; border: 1px solid #dee2e6; border-radius: 4px; padding: 4px;">
                    <figcaption>上传的图片</figcaption>
                  </figure>
                `;
                
                editor.model.change(writer => {
                  const selection = editor.model.document.selection;
                  const insertPosition = selection.getFirstPosition();
                  const viewFragment = editor.data.processor.toView(html);
                  const modelFragment = editor.data.toModel(viewFragment);
                  editor.model.insertContent(modelFragment, insertPosition);
                  resolve(true);
                });
              } catch (error) {
                reject(error);
              }
            });
          },
          
          // 方法3: 使用setHtml方法
          () => {
            return new Promise((resolve, reject) => {
              try {
                const html = `<img src="${result.url}" alt="上传的图片" style="max-width: 80%; height: auto;">`;
                const selection = editor.model.document.selection;
                const insertPosition = selection.getFirstPosition();
                editor.model.change(writer => {
                  writer.insertHtml(html, insertPosition);
                  resolve(true);
                });
              } catch (error) {
                reject(error);
              }
            });
          },
          
          // 方法4: 最终备选 - 直接追加到内容末尾
          () => {
            return new Promise((resolve, reject) => {
              try {
                const currentContent = editor.getData();
                const imageBlock = `
                  <p></p>
                  <figure class="image" style="text-align: center; margin: 1em 0;">
                    <img src="${result.url}" alt="上传的图片" style="max-width: 80%; height: auto; border: 1px solid #dee2e6; border-radius: 4px; padding: 4px;">
                  </figure>
                  <p></p>
                `;
                const newContent = currentContent + imageBlock;
                editor.setData(newContent);
                resolve(true);
              } catch (error) {
                reject(error);
              }
            });
          }
        ];
        
        // 按顺序尝试每种方法
        const tryInsertMethod = async (methodIndex) => {
          if (methodIndex >= insertImageMethods.length) {
            console.error('所有图片插入方法都失败了');
            return false;
          }
          
          try {
            console.log(`尝试图片插入方法 ${methodIndex + 1}...`);
            await insertImageMethods[methodIndex]();
            console.log(`✅ 图片插入方法 ${methodIndex + 1} 成功`);
            return true;
          } catch (error) {
            console.warn(`❌ 图片插入方法 ${methodIndex + 1} 失败:`, error.message);
            return tryInsertMethod(methodIndex + 1);
          }
        };
        
        // 执行插入
        tryInsertMethod(0).then(success => {
          if (success) {
            // 强制更新UI
            setTimeout(() => {
              try {
                editor.editing.view.forceRender();
                console.log('UI更新完成');
              } catch (e) {
                console.warn('UI更新失败:', e);
              }
              
              // 验证图片是否成功插入
              setTimeout(() => {
                const content = editor.getData();
                if (content.includes(result.url)) {
                  console.log('✅ 图片已成功插入到编辑器内容中');
                } else {
                  console.warn('⚠️ 图片可能未正确插入到编辑器中');
                }
              }, 300);
            }, 100);
          }
        });
        
        console.log('图片已插入编辑器，URL:', result.url);
        
        updateNotification(uploadNotification, '图片上传成功', 'success');
        setTimeout(() => removeNotification(uploadNotification), 3000);
      } else {
        throw new Error(result.error?.message || '上传失败');
      }
    })
    .catch(error => {
      console.error('图片上传失败:', error);
      updateNotification(uploadNotification, '图片上传失败: ' + error.message, 'error');
      setTimeout(() => removeNotification(uploadNotification), 5000);
    });
  }

  // 显示通知
  function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type === 'error' ? 'danger' : type} position-fixed`;
    notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    notification.innerHTML = `
      <div class="d-flex align-items-center">
        <div class="spinner-border spinner-border-sm me-2" role="status"></div>
        <div>${message}</div>
      </div>
    `;
    document.body.appendChild(notification);
    return notification;
  }

  // 更新通知
  function updateNotification(notification, message, type) {
    notification.className = `alert alert-${type === 'error' ? 'danger' : type} position-fixed`;
    notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    notification.innerHTML = message;
  }

  // 移除通知
  function removeNotification(notification) {
    if (notification && notification.parentNode) {
      notification.parentNode.removeChild(notification);
    }
  }

  // 获取CSRF令牌
  function getCsrfToken() {
    const token = document.querySelector('meta[name="csrf-token"]');
    return token ? token.getAttribute('content') : '';
  }

  // 页面加载完成后初始化编辑器
  document.addEventListener('DOMContentLoaded', () => {
    console.log('DOM加载完成，初始化编辑器...');
    document.querySelectorAll('textarea.js-rich-text').forEach(textarea => {
      console.log('找到编辑器文本框:', textarea);
      initEditor(textarea);
    });
  });
})();
