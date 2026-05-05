window.addEventListener('DOMContentLoaded', function() {
  document.querySelectorAll('input[type="file"][id^="id_image"]').forEach(function(imageInput) {
    const preview = document.getElementById('admin-preview');
    const cropBtn = document.getElementById('admin-cropBtn');
    let cropper;

    imageInput.addEventListener('change', function(e) {
      const file = e.target.files[0];
      if (file) {
        const url = URL.createObjectURL(file);
        preview.src = url;
        preview.style.display = 'block';
        cropBtn.style.display = 'inline-block';
        if (cropper) cropper.destroy();
        cropper = new Cropper(preview, { aspectRatio: 3/1 });
      }
    });

    cropBtn.addEventListener('click', function() {
      if (cropper) {
        cropper.getCroppedCanvas().toBlob(function(blob) {
          const dataTransfer = new DataTransfer();
          dataTransfer.items.add(new File([blob], imageInput.files[0] ? imageInput.files[0].name : 'cropped.png', {type: blob.type}));
          imageInput.files = dataTransfer.files;
          alert('Cropped! Now click Save to upload.');
        });
      }
    });
  });
}); 