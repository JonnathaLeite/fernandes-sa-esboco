<?php
/**
 * Páginas criadas no painel que não têm modelo próprio no tema.
 *
 * @package FernandesSa
 */

get_header();
while ( have_posts() ) :
	the_post();
	?>
<main id="conteudo">
	{{ capa }}
	<div class="wrap section policy"><?php the_content(); ?></div>
</main>
	<?php
endwhile;
get_footer();
